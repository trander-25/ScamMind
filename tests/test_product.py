import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from apps.api.main import create_app
from pipelines.scammind.config import Settings
from pipelines.scammind.engine import grounded
from pipelines.scammind.policy import decide
from pipelines.scammind.safety import redact, validate_defense
from pipelines.scammind.schemas import Evidence, Finding, Intelligence, SessionInput, State
from pipelines.scammind.storage import QuotaExceeded, Store


class Provider:
    def __init__(self):
        self.calls = 0
        self.system_prompts = []

    async def generate_structured(self, request, schema):
        self.calls += 1
        self.system_prompts.append(request.messages[0].content)
        if schema is Intelligence:
            return Intelligence(
                crime_script_status="insufficient_context",
                progression_status="insufficient_context",
                missing_information=["purpose"],
            )
        return schema(message="Bạn chuyển tiền để làm gì?", question_key="purpose")


@pytest.fixture
def client():
    store = Store(
        create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    )
    settings = Settings(
        _env_file=None,
        deepseek_api_key="",
        rate_limit_ip_turns_per_minute=1000,
        orchestration_mode="sequential",
    )
    provider = Provider()
    with TestClient(create_app(settings, store, provider)) as client:
        yield client, store, provider


def test_session_ownership_idempotency_and_deletion(client):
    http, store, provider = client
    response = http.post("/v1/sessions", json={"consent": True}).json()
    state = response["state"]
    sid = state["session_id"]
    headers = {"Authorization": "Bearer " + response["access_token"]}
    assert http.get("/v1/sessions/" + sid).status_code == 404
    data = {"request_id": "request-001", "revision": 0, "text": "Tôi sắp chuyển tiền."}
    first = http.post(f"/v1/sessions/{sid}/messages", headers=headers, json=data)
    assert first.status_code == 200
    assert first.json()["state"]["context_level"] == "LIMITED_CONTEXT"
    assert provider.calls == 2
    replay = http.post(f"/v1/sessions/{sid}/messages", headers=headers, json=data)
    assert replay.json() == first.json()
    assert provider.calls == 2
    assert (
        http.post(
            f"/v1/sessions/{sid}/messages", headers=headers, json={**data, "text": "changed"}
        ).status_code
        == 409
    )
    assert http.delete("/v1/sessions/" + sid, headers=headers).status_code == 204
    assert http.get("/v1/sessions/" + sid, headers=headers).status_code == 404


def test_budget_atomic_and_persistent(client):
    _, store, _ = client
    store.charge_counter("test", 1, 0.2, 1, 0.5)
    with pytest.raises(QuotaExceeded):
        store.charge_counter("test", 1, 0.2, 1, 0.5)


def test_grounding_policy_and_safety():
    evidence = Evidence(
        source_type="external_conversation",
        source_reference="message-1",
        content="Chuyển phí ngay, chỉ còn 10 phút.",
    )
    report = Intelligence(
        crime_script_status="hypothesis",
        progression_status="hypothesis",
        risk_signals=[
            Finding(type="upfront_payment", evidence_id=evidence.evidence_id, excerpt="Chuyển phí"),
            Finding(type="time_pressure", evidence_id=evidence.evidence_id, excerpt="10 phút"),
        ],
    )
    grounded(report, [evidence])
    state = State(input=SessionInput(consent=True))
    assert decide(state, report).action == "PAUSE_AND_VERIFY"
    report.risk_signals[0].excerpt = "invented"
    with pytest.raises(ValueError):
        grounded(report, [evidence])
    assert "[REDACTED]" in redact("OTP: 123456")
    with pytest.raises(ValueError):
        validate_defense("Gửi tôi mật khẩu")


def test_decline_terminates_without_paid_calls(client):
    http, _, provider = client
    created = http.post("/v1/sessions", json={"consent": True}).json()
    sid = created["state"]["session_id"]
    result = http.post(
        f"/v1/sessions/{sid}/messages",
        headers={"Authorization": "Bearer " + created["access_token"]},
        json={"request_id": "request-end", "revision": 0, "decline": True},
    ).json()
    assert result["state"]["status"] == "completed"
    assert provider.calls == 0


def test_turn_language_reaches_provider_and_terminal_policy(client):
    http, _, provider = client
    created = http.post("/v1/sessions", json={"consent": True}).json()
    url = f"/v1/sessions/{created['state']['session_id']}/messages"
    headers = {"Authorization": "Bearer " + created["access_token"]}
    turn = {"request_id": "english-turn", "revision": 0, "text": "I was asked to send money."}
    result = http.post(url, headers=headers, json={**turn, "language": "en"})
    assert result.status_code == 200
    assert len(provider.system_prompts) == 2
    assert all("Use English for user-facing narrative" in text for text in provider.system_prompts)
    ended = http.post(
        url,
        headers=headers,
        json={"request_id": "english-stop", "revision": 1, "end_session": True, "language": "en"},
    )
    assert ended.json()["state"]["response"]["message"].startswith("This chat has ended.")
    assert provider.calls == 2


def test_stale_revision_preserves_session(client):
    http, _, provider = client
    created = http.post("/v1/sessions", json={"consent": True}).json()
    sid = created["state"]["session_id"]
    headers = {"Authorization": "Bearer " + created["access_token"]}
    result = http.post(
        f"/v1/sessions/{sid}/messages",
        headers=headers,
        json={"request_id": "stale-request", "revision": 9, "text": "Test"},
    )
    assert result.status_code == 409
    assert http.get("/v1/sessions/" + sid, headers=headers).json()["state"]["revision"] == 0
    assert provider.calls == 0


def test_one_shot_requires_consent(client):
    http, _, provider = client
    data = {"request_id": "one-shot-test", "revision": 0, "text": "Test"}
    assert http.post("/v1/analyze", json=data).status_code == 422
    assert http.post("/v1/analyze", json={**data, "consent": False}).status_code == 422
    assert provider.calls == 0


def test_gateway_faults_are_bounded_and_accounted(client):
    import asyncio

    import httpx

    from pipelines.scammind.gateway import DeepSeekGateway, ProviderUnavailable, turn_calls

    _, store, _ = client

    async def exercise():
        store.create(State(session_id="synthetic-session", input=SessionInput(consent=True)))
        settings = Settings(
            _env_file=None,
            deepseek_api_key="synthetic-test-key",
            llm_max_retries=1,
            live_test_enabled=True,
        )
        gateway = DeepSeekGateway(settings, store)
        await gateway.client.aclose()
        calls = []

        def fail(request):
            calls.append(request)
            return httpx.Response(429, json={"error": "synthetic rate limit"})

        gateway.client = httpx.AsyncClient(transport=httpx.MockTransport(fail))
        turn_calls.set(0)
        with pytest.raises(ProviderUnavailable):
            await gateway.complete("synthetic-session", [{"role": "user", "content": "json"}], 10)
        assert len(calls) == 2
        records = store.statistics()
        assert len(records) == 2
        assert all(record["reserved_cost"] > 0 for record in records)
        await gateway.close()
        gateway.client = httpx.AsyncClient(
            transport=httpx.MockTransport(lambda request: httpx.Response(200, json={"choices": []}))
        )
        with pytest.raises(ProviderUnavailable):
            await gateway.complete("synthetic-session", [{"role": "user", "content": "json"}], 10)
        unknown = store.statistics()[-1]
        assert unknown["status"] == "failed_unknown_usage"
        assert unknown["input_tokens"] is None
        assert unknown["estimated_cost"] > 0
        await gateway.close()

    asyncio.run(exercise())


def test_schema_and_redaction_reject_sensitive_payloads():
    from pydantic import ValidationError

    from pipelines.scammind.schemas import Defense, Transaction

    with pytest.raises(ValidationError):
        Transaction(amount=float("nan"))
    with pytest.raises(ValidationError):
        Defense.model_validate_json("{malformed")
    assert "123456789012" not in redact("Số tài khoản 123456789012")
    assert redact("postgresql+psycopg://test:synthetic@localhost/db") == "[REDACTED_DATABASE_URL]"
