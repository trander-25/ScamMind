import asyncio
import threading
import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.pool import StaticPool

from apps.api.interactive import InteractiveSessions
from apps.api.main import create_app
from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.schemas import Intelligence, SessionInput, State, TurnInput
from pipelines.scammind.storage import Conflict, Store


class Provider:
    def __init__(self):
        self.calls = 0

    async def generate_structured(self, request, schema):
        self.calls += 1
        if schema is Intelligence:
            return Intelligence(
                crime_script_status="insufficient_context",
                progression_status="insufficient_context",
            )
        return schema(message="Bạn chuyển tiền để làm gì?", question_key=f"topic-{self.calls}")


@pytest.fixture
def setup():
    database = Store(
        create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    )
    provider = Provider()
    settings = Settings(
        _env_file=None, rate_limit_ip_turns_per_minute=1000, orchestration_mode="sequential"
    )
    return database, provider, settings


def poll(client, url, headers, predicate):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        response = client.get(url, headers=headers)
        assert response.status_code == 200
        result = response.json()
        if predicate(result):
            return result
        time.sleep(0.01)
    raise AssertionError("Interactive task did not reach the expected state")


def test_creation_and_result_are_returned_before_database_writes_finish(setup, monkeypatch):
    database, provider, settings = setup
    allow_create = threading.Event()
    allow_save = threading.Event()
    original_create, original_save = database.create, database.save

    def create(state, token=None):
        assert allow_create.wait(5)
        return original_create(state, token)

    def save(state, request_id, response):
        assert allow_save.wait(5)
        original_save(state, request_id, response)

    monkeypatch.setattr(database, "create", create)
    monkeypatch.setattr(database, "save", save)
    with TestClient(create_app(settings, database, provider)) as client:
        try:
            response = client.post(
                "/v1/sessions", json={"consent": True}, headers={"Prefer": "respond-async"}
            )
            assert response.status_code == 202
            created = response.json()
            sid = created["state"]["session_id"]
            token = created["access_token"]
            auth = {"Authorization": "Bearer " + token}
            assert client.get(f"/v1/sessions/{sid}", headers=auth).status_code == 200
            assert client.get(f"/v1/sessions/{sid}").status_code == 404
            assert not allow_create.is_set()

            payload = {"revision": 0, "request_id": "lazy-turn-001", "text": "Synthetic input"}
            sent = client.post(
                f"/v1/sessions/{sid}/messages",
                headers={**auth, "Prefer": "respond-async"},
                json=payload,
            )
            assert sent.status_code == 202
            assert not allow_create.is_set()
            assert provider.calls == 0
            allow_create.set()
            status_url = sent.json()["status_url"]
            ready = poll(client, status_url, auth, lambda value: value["status"] == "complete")
            assert ready["persistence"] == "pending"
            assert ready["result"]["state"]["revision"] == 1
            assert provider.calls == 2
            # API filtering must not mutate the full result being written to SQL.
            assert "intelligence" not in ready["result"]["state"]
            replay = client.post(
                f"/v1/sessions/{sid}/messages",
                headers={**auth, "Prefer": "respond-async"},
                json=payload,
            )
            assert replay.status_code == 202
            assert provider.calls == 2
            allow_save.set()
            poll(client, status_url, auth, lambda value: value["persistence"] == "saved")
            assert database.load(sid, token).intelligence is not None
            assert client.delete(f"/v1/sessions/{sid}", headers=auth).status_code == 204
            assert client.get(f"/v1/sessions/{sid}", headers=auth).status_code == 404
        finally:
            allow_create.set()
            allow_save.set()


def test_following_turn_waits_for_previous_save_and_does_not_overtake(setup, monkeypatch):
    database, provider, settings = setup
    allow_save = threading.Event()
    original = database.save

    def save(state, request_id, result):
        if request_id == "queue-turn-001":
            assert allow_save.wait(5)
        original(state, request_id, result)

    monkeypatch.setattr(database, "save", save)
    with TestClient(create_app(settings, database, provider)) as client:
        try:
            created = client.post("/v1/sessions", json={"consent": True}).json()
            sid = created["state"]["session_id"]
            headers = {
                "Prefer": "respond-async",
                "Authorization": "Bearer " + created["access_token"],
            }
            first = client.post(
                f"/v1/sessions/{sid}/messages",
                headers=headers,
                json={
                    "request_id": "queue-turn-001",
                    "revision": 0,
                    "text": "First synthetic input",
                },
            )
            poll(
                client,
                first.json()["status_url"],
                headers,
                lambda value: value["status"] == "complete",
            )
            second = client.post(
                f"/v1/sessions/{sid}/messages",
                headers=headers,
                json={
                    "request_id": "queue-turn-002",
                    "revision": 1,
                    "text": "Second synthetic input",
                },
            )
            assert second.status_code == 202
            assert provider.calls == 2
            allow_save.set()
            final = poll(
                client,
                second.json()["status_url"],
                headers,
                lambda value: value["persistence"] == "saved",
            )
            assert provider.calls == 4
            assert final["result"]["state"]["revision"] == 2
        finally:
            allow_save.set()


def test_failed_final_write_is_reported_without_repeating_ai(setup, monkeypatch):
    database, provider, settings = setup

    def failed_save(*args):
        raise SQLAlchemyError("synthetic storage failure")

    monkeypatch.setattr(database, "save", failed_save)
    with TestClient(create_app(settings, database, provider)) as client:
        created = client.post("/v1/sessions", json={"consent": True}).json()
        sid = created["state"]["session_id"]
        headers = {"Prefer": "respond-async", "Authorization": "Bearer " + created["access_token"]}
        sent = client.post(
            f"/v1/sessions/{sid}/messages",
            headers=headers,
            json={"request_id": "failed-save-001", "revision": 0, "text": "Synthetic input"},
        )
        result = poll(
            client,
            sent.json()["status_url"],
            headers,
            lambda value: value["persistence"] == "failed",
        )
        assert result["status"] == "complete"
        assert result["result"]["state"]["response"]["message"]
        assert result["result"]["storage_error"] == "SQLAlchemyError"
        assert provider.calls == 2


def test_replay_after_cache_restart_uses_durable_record_and_rejects_modified_input(setup):
    database, provider, settings = setup
    database.migrate()

    async def exercise():
        engine = Engine(database, provider, settings)
        state = State(input=SessionInput(consent=True))
        token = database.create(state)
        turn = TurnInput(revision=0, request_id="cached-replay-001", text="Synthetic input")
        original = await engine.turn(state, turn)
        interactive = InteractiveSessions(database, engine, settings)
        restored = database.load(state.session_id, token)
        await interactive.submit(restored, token, turn, outcome=False)
        status = interactive.status(state.session_id, turn.request_id)
        assert status["result"] == original
        assert status["persistence"] == "saved"
        assert provider.calls == 2
        with pytest.raises(Conflict):
            await interactive.submit(
                restored, token, turn.model_copy(update={"text": "Changed input"}), outcome=False
            )
        with pytest.raises(Conflict):
            await interactive.submit(
                restored, token, TurnInput(revision=1, request_id="empty-async-turn"), outcome=False
            )
        assert provider.calls == 2
        # Cache activity must never extend the database retention deadline.
        interactive.sessions[state.session_id].retained_until = time.time() - 1
        with pytest.raises(KeyError):
            interactive.load(state.session_id, token)
        interactive.deleting.add(state.session_id)
        with pytest.raises(Conflict):
            await interactive.register(restored, token)
        interactive.deleting.clear()
        await interactive.close()

    asyncio.run(exercise())
