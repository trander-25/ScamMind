"""Single-worker interactive sessions with tracked inference and deferred final writes."""

import asyncio
import copy
import hashlib
import secrets
import time
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.exc import SQLAlchemyError

from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine, request_fingerprint, turn_has_information
from pipelines.scammind.safety import redact
from pipelines.scammind.schemas import State, TurnInput
from pipelines.scammind.storage import Conflict, QuotaExceeded, Store


@dataclass
class TurnJob:
    fingerprint: str
    draft_text: str = ""
    result: dict[str, Any] | None = None
    persistence: str = "pending"
    task: asyncio.Task[None] | None = None


@dataclass
class LiveSession:
    state: State
    owner: str
    expires: float
    retained_until: float
    creation: asyncio.Task[str]
    jobs: dict[str, TurnJob] = field(default_factory=dict)
    tail: asyncio.Task[None] | None = None
    deleting: bool = False


class InteractiveSessions:
    def __init__(self, store: Store, engine: Engine, settings: Settings):
        self.store, self.engine, self.settings = store, engine, settings
        self.sessions: dict[str, LiveSession] = {}
        self.deleting: set[str] = set()

    def cleanup(self) -> None:
        now = time.monotonic()
        expired = [
            sid
            for sid, live in self.sessions.items()
            if live.expires < now
            and live.creation.done()
            and (live.tail is None or live.tail.done())
        ]
        for sid in expired:
            del self.sessions[sid]

    def _capacity(self) -> None:
        self.cleanup()
        if len(self.sessions) >= self.settings.interactive_max_sessions:
            saved = [
                sid
                for sid, live in self.sessions.items()
                if live.creation.done()
                and not live.creation.cancelled()
                and live.creation.exception() is None
                and (live.tail is None or live.tail.done())
                and all(job.persistence == "saved" for job in live.jobs.values())
            ]
            if saved:
                oldest = min(saved, key=lambda sid: self.sessions[sid].expires)
                del self.sessions[oldest]
        if len(self.sessions) >= self.settings.interactive_max_sessions:
            raise QuotaExceeded("interactive session capacity reached")

    def create(self, state: State) -> tuple[State, str]:
        self._capacity()
        token = secrets.token_urlsafe(32)
        creation = asyncio.create_task(
            asyncio.to_thread(self.store.create, state.model_copy(deep=True), token)
        )
        # Retrieve exceptions even when the client never sends another request.
        creation.add_done_callback(lambda task: None if task.cancelled() else task.exception())
        self.sessions[state.session_id] = LiveSession(
            state=state.model_copy(deep=True),
            owner=hashlib.sha256(token.encode()).hexdigest(),
            expires=time.monotonic() + self.settings.interactive_cache_seconds,
            retained_until=time.time() + self.store.retention_days * 86400,
            creation=creation,
        )
        return state, token

    def load(self, session_id: str, token: str) -> State | None:
        self.cleanup()
        if session_id in self.deleting:
            raise KeyError("session unavailable")
        live = self.sessions.get(session_id)
        if live is None:
            return None
        if (
            live.deleting
            or live.retained_until <= time.time()
            or not secrets.compare_digest(live.owner, hashlib.sha256(token.encode()).hexdigest())
        ):
            raise KeyError("session unavailable")
        live.expires = time.monotonic() + self.settings.interactive_cache_seconds
        return live.state.model_copy(deep=True)

    async def register(self, state: State, token: str) -> LiveSession:
        if state.session_id in self.deleting:
            raise Conflict("session unavailable")
        live = self.sessions.get(state.session_id)
        if live is not None:
            return live
        retained_until = await asyncio.to_thread(self.store.session_expiry, state.session_id)
        if state.session_id in self.deleting:
            raise Conflict("session unavailable")
        # Another request may have registered this session while SQL was being read.
        live = self.sessions.get(state.session_id)
        if live is not None:
            return live
        self._capacity()

        # This session has already been authenticated and loaded from SQL.
        async def existing() -> str:
            return token

        creation = asyncio.create_task(existing())
        live = LiveSession(
            state=state.model_copy(deep=True),
            owner=hashlib.sha256(token.encode()).hexdigest(),
            expires=time.monotonic() + self.settings.interactive_cache_seconds,
            retained_until=retained_until,
            creation=creation,
        )
        self.sessions[state.session_id] = live
        return live

    async def submit(self, state: State, token: str, turn: TurnInput, outcome: bool) -> None:
        live = await self.register(state, token)
        fingerprint = request_fingerprint(turn)
        previous = live.jobs.get(turn.request_id)
        if previous is not None:
            if previous.fingerprint != fingerprint:
                raise Conflict("idempotency key reused with different input")
            return
        if live.deleting:
            raise Conflict("session unavailable")
        if live.state.status != "active" or turn.revision != live.state.revision:
            # SQL remains authoritative for replay records after cache eviction or restart.
            cached = await asyncio.to_thread(
                self.store.claim, live.state, turn.request_id, fingerprint, turn.revision, False
            )
            if cached is not None:
                live.jobs[turn.request_id] = TurnJob(
                    fingerprint, result=cached, persistence="saved"
                )
                return
            raise Conflict("invalid revision or completed session")
        if not turn_has_information(live.state, turn):
            raise Conflict("empty turn")
        if live.tail is not None and not live.tail.done():
            latest = next(job for job in live.jobs.values() if job.task is live.tail)
            if latest.result is None:
                raise Conflict("request in progress")
        if len(live.jobs) >= self.settings.session_max_turns + 2:
            raise QuotaExceeded("session turn limit reached")
        job = TurnJob(fingerprint)
        previous_task = live.tail
        live.jobs[turn.request_id] = job
        job.task = asyncio.create_task(
            self._run(live, job, turn.model_copy(deep=True), previous_task, outcome)
        )
        live.tail = job.task

    async def _run(
        self,
        live: LiveSession,
        job: TurnJob,
        turn: TurnInput,
        previous: asyncio.Task[None] | None,
        outcome: bool,
    ) -> None:
        def publish(result: dict[str, Any]) -> None:
            job.result = result
            live.state = State.model_validate(result["state"])

        try:
            await asyncio.shield(live.creation)
            if previous is not None:
                await asyncio.shield(previous)
            state = live.state.model_copy(deep=True)
            if outcome:
                state.outcome = redact(turn.text)
            live.state = state
            await self.engine.turn(
                state,
                turn,
                on_result=publish,
                on_text=lambda text: setattr(job, "draft_text", text),
            )
            job.persistence = "saved"
        except (SQLAlchemyError, Conflict, QuotaExceeded) as exc:
            job.persistence = "failed"
            if job.result is None:
                job.result = {
                    "state": live.state.model_dump(mode="json"),
                    "error": "storage_unavailable",
                    "message": "Chưa hoàn tất yêu cầu. Hãy kiểm tra trạng thái trước khi gửi lại.",
                }
            # Store only the exception class, never SQL, credentials or request text.
            job.result["storage_error"] = type(exc).__name__
        except Exception:
            job.persistence = "failed"
            if job.result is None:
                job.result = {
                    "state": live.state.model_dump(mode="json"),
                    "error": "request_interrupted",
                    "message": "Lượt xử lý bị gián đoạn. Hãy tải lại phiên để kiểm tra.",
                }
        finally:
            live.expires = time.monotonic() + self.settings.interactive_cache_seconds

    def status(self, session_id: str, request_id: str) -> dict[str, Any] | None:
        live = self.sessions.get(session_id)
        job = live.jobs.get(request_id) if live else None
        if job is None:
            return None
        return {
            "status": "complete" if job.result is not None else "running",
            "result": copy.deepcopy(job.result),
            "persistence": job.persistence,
            "draft_text": job.draft_text if job.result is None else "",
        }

    async def flush(self, session_id: str) -> None:
        live = self.sessions.get(session_id)
        if live is None:
            return
        await asyncio.shield(live.creation)
        if live.tail is not None:
            await asyncio.shield(live.tail)

    async def remove(self, session_id: str) -> None:
        self.deleting.add(session_id)
        live = self.sessions.get(session_id)
        if live is not None:
            live.deleting = True
        try:
            # A failed creation can still be removed after SQL connectivity recovers.
            await asyncio.gather(self.flush(session_id), return_exceptions=True)
            await asyncio.to_thread(self.store.remove, session_id)
        except Exception:
            if live is not None:
                live.deleting = False
            raise
        finally:
            self.deleting.discard(session_id)
        self.sessions.pop(session_id, None)

    async def durable_state(self, state: State, token: str) -> State:
        session_id = state.session_id
        if session_id not in self.sessions:
            return state
        await self.flush(session_id)
        self.sessions.pop(session_id, None)
        return await asyncio.to_thread(self.store.load, session_id, token)

    async def close(self) -> None:
        # Drain tracked writes and inference before closing the provider and connection pool.
        await asyncio.gather(
            *(self.flush(sid) for sid in list(self.sessions)), return_exceptions=True
        )
