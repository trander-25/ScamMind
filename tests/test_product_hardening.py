import asyncio
import time

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, select, update
from sqlalchemy.pool import StaticPool

from apps.api.main import create_app
from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.safety import validate_defense
from pipelines.scammind.schemas import SessionInput, State, TurnInput
from pipelines.scammind.storage import Conflict, QuotaExceeded, Store, counters, requests, sessions


def store():
    result = Store(
        create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    )
    result.migrate()
    return result


def test_rate_limit_returns_429():
    settings = Settings(_env_file=None, rate_limit_ip_turns_per_minute=1)
    with TestClient(create_app(settings, store())) as client:
        assert client.post("/v1/sessions", json={"consent": True}).status_code == 201
        response = client.post("/v1/sessions", json={"consent": True})
        assert response.status_code == 429
        assert response.headers["Retry-After"] == "60"


def test_only_static_ui_assets_can_be_revalidated():
    with TestClient(create_app(Settings(_env_file=None), store())) as client:
        response = client.get("/assets/style.css")
        assert response.status_code == 200
        assert response.headers["Cache-Control"] == "public, max-age=0, must-revalidate"
        cached = client.get(
            "/assets/style.css", headers={"If-None-Match": response.headers["ETag"]}
        )
        assert cached.status_code == 304
        assert "must-revalidate" in cached.headers["Cache-Control"]
        assert client.get("/").headers["Cache-Control"] == "no-store"
        assert (
            client.post("/v1/sessions", json={"consent": True}).headers["Cache-Control"]
            == "no-store"
        )
        assert client.get("/assets/does-not-exist.css").headers["Cache-Control"] == "no-store"


@pytest.mark.parametrize("modes", [("personal", "sandbox"), ("sandbox", "personal")])
def test_public_production_sandbox_shares_visitor_limit_and_preserves_ownership(monkeypatch, modes):
    database = store()
    monkeypatch.setattr(Store, "connect", lambda *args, **kwargs: database)
    settings = Settings(
        _env_file=None,
        app_env="production",
        database_url="postgresql+psycopg://fixture:fixture@localhost/scammind?sslmode=verify-full",
        deepseek_api_key="synthetic-test-key",
        session_secret="synthetic-test-session-secret-32-characters",
        rate_limit_ip_turns_per_minute=1000,
        rate_limit_user_turns_per_minute=2,
    )
    with TestClient(create_app(settings), base_url="https://testserver") as client:
        for mode in modes:
            response = client.post(
                "/v1/sessions",
                json={"consent": True, "mode": mode, "partner_consent": mode == "sandbox"},
            )
            assert response.status_code == 201
            created = response.json()
            url = "/v1/sessions/" + created["state"]["session_id"]
            assert client.get(url).status_code == 404
            assert (
                client.get(
                    url, headers={"Authorization": "Bearer " + created["access_token"]}
                ).status_code
                == 200
            )
        limited = client.post("/v1/sessions", json={"consent": True, "mode": "sandbox"})
        assert limited.status_code == 429
        assert limited.headers["Retry-After"] == "60"


def test_chunked_body_limit_and_host_validation():
    settings = Settings(_env_file=None, max_body_bytes=1024)
    with TestClient(create_app(settings, store())) as client:
        assert (
            client.post("/v1/sessions", content=iter([b"a" * 600, b"b" * 600])).status_code == 413
        )
        assert client.get("/health/live", headers={"Host": "evil.example"}).status_code == 400


def test_recovery_preserves_input_and_replay():
    database = store()
    state = State(input=SessionInput(consent=True))
    token = database.create(state)
    database.claim(state, "request-0001", "fingerprint", 0)
    state.revision = 1
    state.processing = True
    state.messages.append({"role": "user", "content": "Synthetic test input"})
    database.checkpoint(state, "request-0001")
    # A different request cannot overtake a checkpointed running request.
    with pytest.raises(Conflict):
        database.claim(state, "request-0002", "second", 1)
    with database.engine.begin() as connection:
        connection.execute(update(requests).values(created=time.time() - 200))
    restored = database.load(state.session_id, token)
    assert restored.revision == 1 and not restored.processing
    assert restored.messages == state.messages
    result = database.claim(restored, "request-0001", "fingerprint", 0)
    assert result["error"] == "request_interrupted"
    # A delayed worker cannot overwrite a recovered request.
    with pytest.raises(Conflict):
        database.save(state, "request-0001", {"state": state.model_dump()})
    assert database.load(state.session_id, token).processing is False


def test_expiry_purge_deletes_only_expired_sessions():
    database = store()
    expired = State(input=SessionInput(consent=True))
    active = State(input=SessionInput(consent=True))
    database.create(expired)
    token = database.create(active)
    with database.engine.begin() as connection:
        connection.execute(
            update(sessions)
            .where(sessions.c.id == expired.session_id)
            .values(expires=time.time() - 1)
        )
    assert database.purge_expired() == 1
    assert database.load(active.session_id, token).session_id == active.session_id


def test_budget_reservation_rolls_back_all_scopes():
    database = store()
    database.create(State(session_id="synthetic", input=SessionInput(consent=True)))
    settings = Settings(_env_file=None, live_test_enabled=True, live_test_max_llm_calls=1)
    reservation = database.reserve("synthetic", settings.deepseek_model, 0.01, settings)
    database.settle(reservation, 1, 1, 0.001)
    with pytest.raises(QuotaExceeded):
        database.reserve("synthetic", settings.deepseek_model, 0.01, settings)
    with database.engine.connect() as connection:
        rows = list(
            connection.execute(select(counters).where(counters.c.id.like("daily:%"))).mappings()
        )
    assert rows[0]["calls"] == 1
    assert len(database.statistics()) == 1


def test_concurrency_limit_is_shared_by_stores():
    database = store()
    database.create(State(session_id="synthetic", input=SessionInput(consent=True)))
    other = Store(database.engine)
    settings = Settings(_env_file=None, llm_max_concurrent_requests=1)
    reservation = database.reserve("synthetic", settings.deepseek_model, 0.01, settings)
    with pytest.raises(QuotaExceeded):
        other.reserve("synthetic", settings.deepseek_model, 0.01, settings)
    database.failed(reservation, False)
    other.reserve("synthetic", settings.deepseek_model, 0.01, settings)


def test_production_rejects_missing_runtime_configuration():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="production")


def test_turn_timeout_persists_session_without_fake_output():
    class SlowProvider:
        async def generate_structured(self, request, schema):
            await asyncio.sleep(2)
            raise AssertionError("deadline should cancel inference")

    async def exercise():
        database = store()
        settings = Settings(_env_file=None, turn_timeout_seconds=1)
        engine = Engine(database, SlowProvider(), settings)
        state = State(input=SessionInput(consent=True))
        token = database.create(state)
        result = await engine.turn(
            state, TurnInput(revision=0, request_id="timeout-001", text="Synthetic input")
        )
        assert result["error"] == "ai_unavailable"
        restored = database.load(state.session_id, token)
        assert not restored.processing
        assert restored.response is None
        assert restored.messages[0]["content"] == "Synthetic input"

    asyncio.run(exercise())


def test_safety_allows_protective_advice_and_rejects_credential_requests():
    validate_defense("Không cung cấp OTP hoặc mật khẩu cho người khác.")
    validate_defense("Never share your OTP.")
    with pytest.raises(ValueError):
        validate_defense("Please send your OTP.")
    with pytest.raises(ValueError):
        validate_defense("Không cung cấp mật khẩu cho người khác. Hãy gửi OTP cho tôi.")


def test_context_coverage_requires_real_spans_and_benign_flow_can_finish():
    from pipelines.scammind.engine import grounded
    from pipelines.scammind.policy import decide
    from pipelines.scammind.schemas import Evidence, Finding, Intelligence

    evidence = Evidence(
        source_type="user_reported",
        source_reference="test",
        content="Tôi thanh toán bàn đã nhận tại cửa hàng quen.",
    )
    finding = Finding(type="context", evidence_id=evidence.evidence_id, excerpt="cửa hàng quen")
    report = Intelligence(
        crime_script_status="not_applicable",
        progression_status="not_applicable",
        purpose_known=True,
        sufficient_context=True,
        missing_information=["reason_for_checking"],
        context_coverage={"requester": [finding]},
    )
    grounded(report, [evidence])
    state = State(input=SessionInput(consent=True))
    assert decide(state, report).terminal is True
    report.context_coverage["requester"][0].excerpt = "Invented quotation"
    with pytest.raises(ValueError):
        grounded(report, [evidence])


def test_empty_turn_does_not_claim_revision_or_pay():
    database = store()
    state = State(input=SessionInput(consent=True))
    token = database.create(state)
    with pytest.raises(Conflict):
        database.claim(state, "empty-turn", "fingerprint", 0, False)
    assert database.load(state.session_id, token).revision == 0
    assert database.statistics() == []


def test_request_deadline_returns_504_without_a_fabricated_result():
    from fastapi import FastAPI

    from apps.api.security import RequestDeadlineMiddleware

    application = FastAPI()

    @application.post("/v1/sessions")
    async def slow_route():
        await asyncio.sleep(2)

    with TestClient(RequestDeadlineMiddleware(application, 0.01)) as client:
        response = client.post("/v1/sessions")
    assert response.status_code == 504
    assert response.json() == {"error": "request_timeout"}
