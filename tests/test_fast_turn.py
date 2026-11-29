import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.pool import StaticPool

from apps.api.main import create_app
from apps.api.security import MemoryRateLimiter
from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.gateway import DeepSeekGateway
from pipelines.scammind.schemas import (
    Intelligence,
    JointTurn,
    SessionInput,
    State,
    Transaction,
    TurnInput,
)
from pipelines.scammind.storage import QuotaExceeded, Store, counters


def database():
    store = Store(
        create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    )
    store.migrate()
    return store


def test_joint_turn_uses_one_call_and_keeps_mandatory_policy():
    class Provider:
        calls = 0

        async def generate_structured_stream(self, request, schema, on_text):
            self.calls += 1
            on_text("Hãy xác minh độc lập. Bạn chuyển tiền để làm gì?")
            return JointTurn(
                message="Hãy xác minh độc lập. Bạn chuyển tiền để làm gì?",
                question_key="purpose",
                intelligence=Intelligence(
                    crime_script_status="insufficient_context",
                    progression_status="insufficient_context",
                ),
            )

    async def run():
        store, provider = database(), Provider()
        state = State(
            input=SessionInput(
                consent=True, mode="sandbox", transaction=Transaction(mandatory_warning=True)
            )
        )
        store.create(state)
        drafts = []
        result = await Engine(store, provider, Settings(_env_file=None)).turn(
            state,
            TurnInput(revision=0, request_id="joint-synthetic-01", text="Synthetic input"),
            on_text=drafts.append,
        )
        assert "error" not in result
        assert provider.calls == 1
        assert state.decision.action == "PAUSE_AND_VERIFY"
        assert all("tạm dừng" in draft for draft in drafts)
        assert "tạm dừng" in state.response.message

    asyncio.run(run())


def test_output_adapter_audits_extra_metadata_but_rejects_invalid_enum():
    async def run():
        gateway = DeepSeekGateway(Settings(_env_file=None), database())
        payload = {
            "crime_script_status": "hypothesis",
            "progression_status": "hypothesis",
            "risk_signals": [
                {
                    "type": "upfront_payment",
                    "evidence_id": "synthetic",
                    "excerpt": "fee",
                    "note": "extra metadata",
                }
            ],
        }
        report = gateway.validate_output("synthetic-id", json.dumps(payload), Intelligence)
        assert report.risk_signals[0].excerpt == "fee"
        assert gateway.output_adjustments["synthetic-id"] == ["risk_signals.0.note"]
        payload["progression_status"] = "invented"
        with pytest.raises(ValidationError):
            gateway.validate_output("synthetic-invalid", json.dumps(payload), Intelligence)
        await gateway.close()

    asyncio.run(run())


def test_long_context_and_explicit_byte_limit():
    value = "Nội dung kể lại tình huống. " * 1500
    assert len(value) > 8000
    assert TurnInput(revision=0, request_id="long-synthetic-01", text=value).text == value
    assert len(value.encode()) < Settings(_env_file=None).llm_max_input_bytes
    with pytest.raises(ValidationError):
        TurnInput(revision=0, request_id="long-synthetic-02", text="x" * 64001)

    class Provider:
        async def generate_structured(self, request, schema):
            return JointTurn(
                message="Bạn chuyển tiền để làm gì?",
                question_key="purpose",
                intelligence=Intelligence(
                    crime_script_status="insufficient_context",
                    progression_status="insufficient_context",
                ),
            )

    with TestClient(create_app(Settings(_env_file=None), database(), Provider())) as client:
        created = client.post("/v1/sessions", json={"consent": True}).json()
        response = client.post(
            "/v1/sessions/" + created["state"]["session_id"] + "/messages",
            headers={"Authorization": "Bearer " + created["access_token"]},
            json={"request_id": "body-over-100kb", "revision": 0, "text": "ệ" * 40000},
        )
        assert response.status_code == 200
        assert "error" not in response.json()


def test_memory_limits_are_bounded_atomic_and_expire(monkeypatch):
    limiter = MemoryRateLimiter(2)
    limiter.charge([("ip", 2), ("visitor", 1)])
    with pytest.raises(QuotaExceeded):
        limiter.charge([("ip", 2), ("visitor", 1)])
    assert limiter.counts["ip"] == 1
    with pytest.raises(QuotaExceeded):
        limiter.charge([("extra", 100)])
    monkeypatch.setattr("apps.api.security.time.time", lambda: (limiter.window + 1) * 60)
    limiter.charge([("extra", 100)])
    assert limiter.counts == {"extra": 1}


def test_shared_counter_limits_rollback_together():
    store = database()
    store.charge_counter("visitor", 1, 0, 1, 1)
    with pytest.raises(QuotaExceeded):
        store.charge_limits([("ip", 1, 0, 100, 1), ("visitor", 1, 0, 1, 1)])
    with store.engine.connect() as connection:
        assert (
            connection.execute(select(counters.c.id).where(counters.c.id == "ip")).first() is None
        )
