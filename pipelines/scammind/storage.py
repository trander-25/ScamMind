import hashlib
import secrets
import time
from datetime import UTC, datetime
from typing import Any

import certifi
from sqlalchemy import (
    JSON,
    Column,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    delete,
    func,
    insert,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.engine import Engine, make_url

from .config import Settings
from .schemas import State

metadata = MetaData()
sessions = Table(
    "scam_sessions",
    metadata,
    Column("id", String(36), primary_key=True),
    Column("owner", String(64), nullable=False),
    Column("revision", Integer, nullable=False),
    Column("expires", Float, nullable=False),
    Column("state", JSON, nullable=False),
)
requests = Table(
    "scam_requests",
    metadata,
    Column("id", String(150), primary_key=True),
    Column("session_id", String(36), index=True),
    Column("fingerprint", String(64)),
    Column("status", String(20)),
    Column("response", JSON),
    Column("created", Float),
)
counters = Table(
    "scam_counters",
    metadata,
    Column("id", String(150), primary_key=True),
    Column("calls", Integer, nullable=False),
    Column("cost", Float, nullable=False),
)
usage = Table(
    "llm_usage",
    metadata,
    Column("id", String(36), primary_key=True),
    Column("session_id", String(36), index=True),
    Column("created", Float),
    Column("status", String(30)),
    Column("model", String(100)),
    Column("input_tokens", Integer),
    Column("output_tokens", Integer),
    Column("estimated_cost", Float),
    Column("reserved_cost", Float),
)


class Conflict(Exception):
    pass


class QuotaExceeded(Exception):
    pass


class Store:
    def __init__(self, engine: Engine, retention_days: int = 7, lease_seconds: int = 120):
        self.engine = engine
        self.retention_days = retention_days
        self.lease_seconds = lease_seconds

    @classmethod
    def connect(
        cls,
        url: str,
        retention_days: int = 7,
        timeout_seconds: int = 5,
        pool_size: int = 3,
        max_overflow: int = 2,
    ) -> "Store":
        parsed = make_url(url)
        options: dict[str, Any] = {}
        if parsed.get_backend_name() == "postgresql":
            parsed = parsed.update_query_dict({"sslrootcert": certifi.where()})
            options = {
                "pool_size": pool_size,
                "max_overflow": max_overflow,
                "pool_recycle": 900,
                "pool_use_lifo": True,
                "pool_timeout": timeout_seconds,
                "connect_args": {
                    "connect_timeout": timeout_seconds,
                    "options": (
                        f"-c statement_timeout={timeout_seconds * 1000} "
                        f"-c lock_timeout={timeout_seconds * 1000}"
                    ),
                },
            }
        return cls(
            create_engine(parsed, pool_pre_ping=True, hide_parameters=True, **options),
            retention_days,
        )

    def migrate(self) -> None:
        metadata.create_all(self.engine)

    def create(self, state: State, token: str | None = None) -> str:
        token = token or secrets.token_urlsafe(32)
        with self.engine.begin() as connection:
            connection.execute(
                insert(sessions).values(
                    id=state.session_id,
                    owner=hashlib.sha256(token.encode()).hexdigest(),
                    revision=state.revision,
                    expires=time.time() + self.retention_days * 86400,
                    state=state.model_dump(mode="json"),
                )
            )
        return token

    def load(self, session_id: str, token: str) -> State:
        with self.engine.connect() as connection:
            row = (
                connection.execute(select(sessions).where(sessions.c.id == session_id))
                .mappings()
                .first()
            )
        if (
            row is None
            or row["expires"] < time.time()
            or not secrets.compare_digest(row["owner"], hashlib.sha256(token.encode()).hexdigest())
        ):
            raise KeyError("session unavailable")
        state = State.model_validate(row["state"])
        if row["revision"] != state.revision or state.processing:
            self.recover(session_id)
            with self.engine.connect() as connection:
                snapshot: dict[str, Any] = connection.execute(
                    select(sessions.c.state).where(sessions.c.id == session_id)
                ).scalar_one()
            state = State.model_validate(snapshot)
        return state

    def session_expiry(self, session_id: str) -> float:
        """Return the fixed retention deadline for an already authenticated session."""
        with self.engine.connect() as connection:
            expiry = connection.execute(
                select(sessions.c.expires).where(sessions.c.id == session_id)
            ).scalar_one_or_none()
        if expiry is None or expiry <= time.time():
            raise Conflict("session unavailable")
        return float(expiry)

    def recover(self, session_id: str) -> None:
        with self.engine.begin() as connection:
            row = (
                connection.execute(
                    select(sessions).where(sessions.c.id == session_id).with_for_update()
                )
                .mappings()
                .first()
            )
            if row is None:
                return
            pending = (
                connection.execute(
                    select(requests).where(
                        requests.c.session_id == session_id,
                        requests.c.status == "running",
                        requests.c.created < time.time() - self.lease_seconds,
                    )
                )
                .mappings()
                .first()
            )
            if pending is None:
                return
            state = State.model_validate(row["state"])
            state.revision = row["revision"]
            state.processing = False
            state.response = None
            state.timeline.append({"task": "recovery", "status": "interrupted"})
            result = {
                "state": state.model_dump(mode="json"),
                "error": "request_interrupted",
                "message": "Lượt trước bị gián đoạn. Dữ liệu đã lưu được khôi phục.",
            }
            connection.execute(
                update(sessions)
                .where(sessions.c.id == session_id)
                .values(state=state.model_dump(mode="json"))
            )
            connection.execute(
                update(requests)
                .where(requests.c.id == pending["id"])
                .values(status="complete", response=result)
            )

    def claim(
        self,
        state: State,
        request_id: str,
        fingerprint: str,
        expected_revision: int,
        has_new_information: bool = True,
        checkpoint_state: State | None = None,
    ) -> dict[str, Any] | None:
        key = state.session_id + ":" + request_id
        with self.engine.begin() as connection:
            # Serialize claims, save and deletion on the session row across workers.
            locked = connection.execute(
                select(sessions.c.id)
                .where(sessions.c.id == state.session_id, sessions.c.expires > time.time())
                .with_for_update()
            ).first()
            if locked is None:
                raise Conflict("session unavailable")
            row = (
                connection.execute(select(requests).where(requests.c.id == key)).mappings().first()
            )
            if row:
                if row["fingerprint"] != fingerprint:
                    raise Conflict("idempotency key reused with different input")
                if row["status"] == "complete":
                    return dict(row["response"])
                raise Conflict(
                    "request in progress or interrupted; inspect session before retrying"
                )
            running = connection.execute(
                select(requests.c.id).where(
                    requests.c.session_id == state.session_id, requests.c.status == "running"
                )
            ).first()
            if (
                not has_new_information
                or running
                or expected_revision != state.revision
                or state.status != "active"
            ):
                raise Conflict("invalid revision or completed session")
            values: dict[str, Any] = {"revision": state.revision + 1}
            if checkpoint_state is not None:
                if (
                    checkpoint_state.session_id != state.session_id
                    or checkpoint_state.revision != state.revision + 1
                    or not checkpoint_state.processing
                ):
                    raise ValueError("invalid checkpoint state")
                values["state"] = checkpoint_state.model_dump(mode="json")
            result = connection.execute(
                update(sessions)
                .where(sessions.c.id == state.session_id, sessions.c.revision == state.revision)
                .values(**values)
            )
            if result.rowcount != 1:
                raise Conflict("revision changed")
            connection.execute(
                insert(requests).values(
                    id=key,
                    session_id=state.session_id,
                    fingerprint=fingerprint,
                    status="running",
                    created=time.time(),
                )
            )
        return None

    def checkpoint(self, state: State, request_id: str) -> None:
        with self.engine.begin() as connection:
            changed = connection.execute(
                update(sessions)
                .where(
                    sessions.c.id == state.session_id,
                    sessions.c.revision == state.revision,
                    sessions.c.expires > time.time(),
                )
                .values(state=state.model_dump(mode="json"))
            )
            if changed.rowcount != 1:
                raise Conflict("session removed or revision changed")

    def save(self, state: State, request_id: str, response: dict[str, Any]) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                select(sessions.c.id).where(sessions.c.id == state.session_id).with_for_update()
            ).first()
            pending = connection.execute(
                update(requests)
                .where(
                    requests.c.id == state.session_id + ":" + request_id,
                    requests.c.status == "running",
                )
                .values(status="complete", response=response)
            )
            if pending.rowcount != 1:
                raise Conflict("request recovered or removed")
            changed = connection.execute(
                update(sessions)
                .where(sessions.c.id == state.session_id, sessions.c.revision == state.revision)
                .values(state=state.model_dump(mode="json"), revision=state.revision)
            )
            if changed.rowcount != 1:
                raise Conflict("session removed or superseded")

    def remove(self, session_id: str) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                select(sessions.c.id).where(sessions.c.id == session_id).with_for_update()
            ).first()
            connection.execute(delete(requests).where(requests.c.session_id == session_id))
            connection.execute(
                update(usage).where(usage.c.session_id == session_id).values(session_id=None)
            )
            connection.execute(delete(sessions).where(sessions.c.id == session_id))

    def charge_counter(
        self, key: str, calls: int, cost: float, max_calls: int, max_cost: float
    ) -> None:
        self.charge_limits([(key, calls, cost, max_calls, max_cost)])

    def charge_limits(self, limits: list[tuple[str, int, float, int, float]]) -> None:
        """Charge related limits atomically, sharing one database transaction."""
        with self.engine.begin() as connection:
            for key, calls, cost, max_calls, max_cost in limits:
                self.charge_in(connection, key, calls, cost, max_calls, max_cost)

    def charge_in(
        self, connection: Any, key: str, calls: int, cost: float, max_calls: int, max_cost: float
    ) -> None:
        if calls > max_calls or cost > max_cost:
            raise QuotaExceeded("usage limit reached")
        statement = (
            pg_insert(counters)
            if self.engine.dialect.name == "postgresql"
            else sqlite_insert(counters)
        )
        changed = connection.execute(
            statement.values(id=key, calls=calls, cost=cost)
            .on_conflict_do_update(
                index_elements=[counters.c.id],
                set_={"calls": counters.c.calls + calls, "cost": counters.c.cost + cost},
                where=(counters.c.calls + calls <= max_calls)
                & (counters.c.cost + cost <= max_cost),
            )
            .returning(counters.c.id)
        ).first()
        if changed is None:
            raise QuotaExceeded("usage limit reached")

    def ensure_counter(self, connection: Any, key: str) -> None:
        statement = (
            pg_insert(counters)
            if self.engine.dialect.name == "postgresql"
            else sqlite_insert(counters)
        )
        connection.execute(statement.values(id=key, calls=0, cost=0.0).on_conflict_do_nothing())

    def reserve(self, session_id: str, model: str, amount: float, settings: Settings) -> str:
        day = datetime.now(UTC).date().isoformat()
        reservation = secrets.token_hex(16)
        with self.engine.begin() as connection:
            # Acquire the global mutex first, then take a fresh READ COMMITTED snapshot
            # for the active count. Combining these in one CTE would risk a stale snapshot.
            statement = (
                pg_insert(counters)
                if self.engine.dialect.name == "postgresql"
                else sqlite_insert(counters)
            )
            connection.execute(
                statement.values(id="inflight-lock", calls=0, cost=0.0).on_conflict_do_update(
                    index_elements=[counters.c.id], set_={"calls": counters.c.calls}
                )
            )
            active_count = (
                select(func.count())
                .select_from(usage)
                .where(
                    usage.c.status.in_(["reserved", "failed_unknown_usage"]),
                    usage.c.created > time.time() - settings.turn_timeout_seconds - 15,
                )
                .scalar_subquery()
            )
            existing = connection.execute(
                select(sessions.c.id, active_count)
                .where(sessions.c.id == session_id, sessions.c.expires > time.time())
                .with_for_update(of=sessions)
            ).first()
            if existing is None:
                raise Conflict("session removed before inference")
            if existing[1] >= settings.llm_max_concurrent_requests:
                raise QuotaExceeded("AI concurrency limit reached")
            scopes = [
                (
                    "daily:" + day,
                    settings.llm_max_calls_per_day,
                    settings.llm_max_daily_estimated_cost_usd,
                )
            ]
            if settings.live_test_enabled:
                scopes.append(
                    (
                        "live-tests-lifetime",
                        settings.live_test_max_llm_calls,
                        settings.live_test_max_estimated_cost_usd,
                    )
                )
            for key, max_calls, max_cost in scopes:
                self.charge_in(connection, key, 1, amount, max_calls, max_cost)
            connection.execute(
                insert(usage).values(
                    id=reservation,
                    session_id=session_id,
                    created=time.time(),
                    status="reserved",
                    model=model,
                    reserved_cost=amount,
                    estimated_cost=amount,
                )
            )
        return reservation

    def failed(self, reservation: str, uncertain: bool = True) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                update(usage)
                .where(usage.c.id == reservation, usage.c.status == "reserved")
                .values(status="failed_unknown_usage" if uncertain else "rejected")
            )

    def complete_unknown(self, reservation: str) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                update(usage)
                .where(usage.c.id == reservation)
                .values(status="completed_unknown_usage")
            )

    def purge_expired(self) -> int:
        with self.engine.connect() as connection:
            expired: list[str] = list(
                connection.execute(
                    select(sessions.c.id).where(sessions.c.expires < time.time()).limit(100)
                ).scalars()
            )
        for session_id in expired:
            self.remove(session_id)
        return len(expired)

    def ready(self) -> None:
        with self.engine.connect() as connection:
            connection.execute(select(sessions.c.id).limit(1))

    def request_status(self, session_id: str, request_id: str) -> dict[str, Any]:
        with self.engine.connect() as connection:
            row = (
                connection.execute(
                    select(requests).where(requests.c.id == session_id + ":" + request_id)
                )
                .mappings()
                .first()
            )
        if row is None:
            return {"status": "not_found"}
        return {"status": row["status"], "result": row["response"]}

    def settle(self, reservation: str, input_tokens: int, output_tokens: int, cost: float) -> None:
        with self.engine.begin() as connection:
            connection.execute(
                update(usage)
                .where(usage.c.id == reservation)
                .values(
                    status="completed",
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    estimated_cost=cost,
                )
            )
        # Counters retain conservative reservations, including ambiguous failures and retries.

    def statistics(self) -> list[dict[str, Any]]:
        with self.engine.connect() as connection:
            return [dict(row) for row in connection.execute(select(usage)).mappings()]
