import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from apps.api.interactive import InteractiveBusy, InteractiveSessions, TurnJob
from apps.api.main import create_app
from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine, canonicalize_quote_case, grounded
from pipelines.scammind.schemas import (
    Evidence,
    Finding,
    Intelligence,
    JointTurn,
    SessionInput,
    State,
    TurnInput,
)
from pipelines.scammind.storage import Store


def database():
    result = Store(
        create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    )
    result.migrate()
    return result


class Provider:
    calls = 0

    async def generate_structured(self, request, schema):
        self.calls += 1
        return JointTurn(
            message="Thông tin đã rõ. Hãy đối chiếu trước khi thanh toán.",
            suggested_questions=["Tôi nên đối chiếu hóa đơn thế nào?", "Cần lưu bằng chứng gì?"],
            intelligence=Intelligence(
                crime_script_status="not_applicable",
                progression_status="not_applicable",
                purpose_known=True,
                sufficient_context=True,
            ),
        )


def test_checkpoint_is_atomic_and_chat_can_continue_after_terminal_advice(monkeypatch):
    async def run():
        store, provider = database(), Provider()
        state = State(input=SessionInput(consent=True))
        token = store.create(state)
        original = provider.generate_structured

        async def verify(request, schema):
            persisted = store.load(state.session_id, token)
            assert persisted.processing and persisted.messages[-1]["role"] == "user"
            assert persisted.revision == provider.calls + 1
            payload = json.loads(request.messages[1].content)
            if provider.calls:
                assert payload["previous_assessment"]["purpose_known"] is True
                assert payload["previous_assessment"]["sufficient_context"] is True
            else:
                assert "previous_assessment" not in payload
            return await original(request, schema)

        provider.generate_structured = verify
        monkeypatch.setattr(
            store, "checkpoint", lambda *args: pytest.fail("separate checkpoint transaction")
        )
        engine = Engine(store, provider, Settings(_env_file=None))
        for index in range(2):
            result = await engine.turn(
                state,
                TurnInput(
                    revision=index,
                    request_id=f"atomic-check-{index}",
                    text="Synthetic verified purchase",
                ),
            )
            assert "error" not in result
            assert state.decision.terminal and state.status == "active"
            assert len(state.response.suggested_questions) == 2
        assert provider.calls == 2

    asyncio.run(run())


def test_cache_evicts_saved_session_and_preserves_sql_ownership():
    async def run():
        store = database()
        settings = Settings(_env_file=None, interactive_max_sessions=1)
        registry = InteractiveSessions(store, Engine(store, Provider(), settings), settings)
        first, owner = registry.create(State(input=SessionInput(consent=True)))
        await registry.flush(first.session_id)
        with pytest.raises(KeyError):
            registry.load(first.session_id, "different-owner")
        second, _ = registry.create(State(input=SessionInput(consent=True)))
        assert first.session_id not in registry.sessions
        assert store.load(first.session_id, owner).session_id == first.session_id
        assert second.session_id in registry.sessions
        await registry.close()

    asyncio.run(run())


def test_payload_cap_rejects_before_creating_oversized_session():
    async def run():
        store = database()
        settings = Settings(_env_file=None, interactive_cache_max_bytes=1024)
        registry = InteractiveSessions(store, Engine(store, Provider(), settings), settings)
        state = State(
            input=SessionInput(consent=True), messages=[{"role": "user", "content": "x" * 3000}]
        )
        with pytest.raises(InteractiveBusy):
            registry.create(state)
        assert not registry.sessions
        await registry.close()

    asyncio.run(run())


def test_cache_ttl_preserves_output_until_final_save_and_prunes_unstarted_results():
    async def run():
        store = database()
        settings = Settings(_env_file=None, interactive_recent_results=2)
        registry = InteractiveSessions(store, Engine(store, Provider(), settings), settings)
        state, _ = registry.create(State(input=SessionInput(consent=True)))
        await registry.flush(state.session_id)
        live = registry.sessions[state.session_id]
        for index in range(4):
            live.jobs[str(index)] = TurnJob(
                str(index), result={"error": "service_busy"}, persistence="not_started"
            )
        registry.trim_results(live)
        assert set(live.jobs) == {"2", "3"}
        live.jobs["unsaved"] = TurnJob(
            "unsaved", result={"state": state.model_dump(mode="json")}, persistence="failed"
        )
        live.expires = 0
        registry.cleanup()
        assert state.session_id in registry.sessions
        live.jobs["unsaved"].persistence = "saved"
        registry.cleanup()
        assert state.session_id not in registry.sessions
        await registry.close()

    asyncio.run(run())


def test_old_cached_results_are_trimmed_but_replay_remains_durable():
    async def run():
        store = database()
        settings = Settings(_env_file=None, interactive_recent_results=2)
        registry = InteractiveSessions(store, Engine(store, Provider(), settings), settings)
        state, owner = registry.create(State(input=SessionInput(consent=True)))
        for i in range(4):
            current = registry.load(state.session_id, owner)
            await registry.submit(
                current,
                owner,
                TurnInput(
                    revision=i, request_id=f"prune-request-{i}", text=f"Synthetic follow-up {i}"
                ),
                False,
            )
            await registry.flush(state.session_id)
        assert len(registry.sessions[state.session_id].jobs) <= 2
        assert store.request_status(state.session_id, "prune-request-0")["status"] == "complete"
        assert store.load(state.session_id, owner).revision == 4
        await registry.close()

    asyncio.run(run())


def test_full_queue_rejects_before_claiming_or_calling_model():
    async def run():
        store = database()
        started, release = asyncio.Event(), asyncio.Event()

        class SlowProvider(Provider):
            async def generate_structured(self, request, schema):
                started.set()
                await release.wait()
                return await super().generate_structured(request, schema)

        provider = SlowProvider()
        settings = Settings(
            _env_file=None, interactive_max_running_turns=1, interactive_max_queued_turns=0
        )
        registry = InteractiveSessions(store, Engine(store, provider, settings), settings)
        first, owner = registry.create(State(input=SessionInput(consent=True)))
        second, other = registry.create(State(input=SessionInput(consent=True)))
        try:
            await registry.submit(
                first,
                owner,
                TurnInput(revision=0, request_id="first-queue-test", text="Synthetic input"),
                False,
            )
            await asyncio.wait_for(started.wait(), 2)
            with pytest.raises(InteractiveBusy):
                await registry.submit(
                    second,
                    other,
                    TurnInput(revision=0, request_id="second-queue-test", text="Synthetic input"),
                    False,
                )
            await registry.sessions[second.session_id].creation
            assert store.load(second.session_id, other).revision == 0
        finally:
            release.set()
            await registry.close()
        assert provider.calls == 1

    asyncio.run(run())


def test_authenticated_get_warms_cache_and_avoids_repeated_sql_loads(monkeypatch):
    store, provider = database(), Provider()
    calls = []
    original = store.load

    def load(*args):
        calls.append(args[0])
        return original(*args)

    monkeypatch.setattr(store, "load", load)
    with TestClient(create_app(Settings(_env_file=None), store, provider)) as client:
        created = client.post("/v1/sessions", json={"consent": True}).json()
        path = "/v1/sessions/" + created["state"]["session_id"]
        auth = {"Authorization": "Bearer " + created["access_token"]}
        assert client.get(path, headers=auth).status_code == 200
        assert client.get(path, headers=auth).status_code == 200
        assert client.get(path).status_code == 404
        assert len(calls) == 1


@pytest.mark.parametrize("invalid_core", [False, True])
def test_optional_hypothesis_quarantine_does_not_relax_core_grounding(invalid_core):
    async def run():
        class Candidate(Provider):
            async def generate_structured(self, request, schema):
                source = json.loads(request.messages[1].content)["evidence"][0]
                report = Intelligence(
                    crime_script_status="hypothesis",
                    progression_status="hypothesis",
                    risk_signals=[
                        Finding(
                            type="upfront_payment",
                            evidence_id=source["evidence_id"],
                            excerpt="invented quote" if invalid_core else source["content"],
                        )
                    ],
                    manipulation_hypotheses=[
                        Finding(
                            type="hypothesis",
                            evidence_id=source["evidence_id"],
                            excerpt="unsupported interpretation",
                        )
                    ],
                )
                return JointTurn(
                    message="Hãy xác minh yêu cầu trước khi trả phí.", intelligence=report
                )

        store = database()
        state = State(input=SessionInput(consent=True))
        store.create(state)
        result = await Engine(store, Candidate(), Settings(_env_file=None)).turn(
            state,
            TurnInput(
                revision=0, request_id="optional-grounding-test", text="Synthetic upfront fee"
            ),
        )
        if invalid_core:
            assert result["error_code"] == "ungrounded evidence reference"
            assert state.response is None
        else:
            assert "error" not in result
            assert not state.intelligence.manipulation_hypotheses
            assert any(
                t.get("task") == "optional_grounding" and t.get("count") == 1
                for t in state.timeline
            )

    asyncio.run(run())


def test_source_quote_case_adapter_requires_unique_verifiable_span():
    source = Evidence(
        source_type="user_reported", source_reference="synthetic", content="Họ yêu cầu phí trước."
    )
    report = Intelligence(
        crime_script_status="hypothesis",
        progression_status="hypothesis",
        risk_signals=[
            Finding(
                type="upfront_payment",
                evidence_id=source.evidence_id,
                excerpt="họ yêu cầu phí trước",
            )
        ],
    )
    assert canonicalize_quote_case(report, [source]) == 1
    assert report.risk_signals[0].excerpt == "Họ yêu cầu phí trước"
    grounded(report, [source])
    source.content = "Fee then fee"
    report.risk_signals[0].excerpt = "FEE"
    assert canonicalize_quote_case(report, [source]) == 0
    with pytest.raises(ValueError):
        grounded(report, [source])


def test_busy_api_signals_retry_without_calling_provider(monkeypatch):
    async def busy(*args, **kwargs):
        raise InteractiveBusy("synthetic capacity limit")

    monkeypatch.setattr(InteractiveSessions, "submit", busy)
    provider = Provider()
    with TestClient(create_app(Settings(_env_file=None), database(), provider)) as client:
        created = client.post("/v1/sessions", json={"consent": True}).json()
        response = client.post(
            "/v1/sessions/" + created["state"]["session_id"] + "/messages",
            headers={
                "Authorization": "Bearer " + created["access_token"],
                "Prefer": "respond-async",
            },
            json={"revision": 0, "request_id": "busy-http-test", "text": "Synthetic input"},
        )
        assert response.status_code == 503
        assert response.json()["error"] == "service_busy"
        assert response.headers["retry-after"] == "5"
        assert provider.calls == 0
