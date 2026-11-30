import asyncio
import hashlib
import hmac
import json
import secrets
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from scammind_llm_providers.protocol import LLMProvider
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.base import RequestResponseEndpoint
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import Response

from pipelines.scammind.config import Settings
from pipelines.scammind.engine import Engine
from pipelines.scammind.entry import EntryInput, EntryResult, resolve_entry
from pipelines.scammind.gateway import DeepSeekGateway
from pipelines.scammind.safety import redact
from pipelines.scammind.schemas import (
    AnalyzeInput,
    Evidence,
    SessionInput,
    State,
    TurnInput,
    identifier,
)
from pipelines.scammind.storage import Conflict, QuotaExceeded, Store

from .interactive import InteractiveBusy, InteractiveSessions
from .security import (
    BodyLimitMiddleware,
    MemoryRateLimiter,
    RequestDeadlineMiddleware,
    visitor_identity,
)


def create_app(
    settings: Settings | None = None,
    store: Store | None = None,
    provider: LLMProvider | None = None,
) -> FastAPI:
    settings = settings or Settings()
    if settings.app_env == "production" and (provider is not None or store is not None):
        raise ValueError("production uses configured PostgreSQL and DeepSeek gateway")
    Path("local").mkdir(exist_ok=True)
    database = store or Store.connect(
        settings.database_url.get_secret_value(),
        settings.retention_days,
        settings.database_timeout_seconds,
        settings.database_pool_size,
        settings.database_max_overflow,
    )
    gateway = provider or DeepSeekGateway(settings, database)
    database.lease_seconds = settings.request_lease_seconds
    cookie_secret = settings.session_secret.get_secret_value().encode() or secrets.token_bytes(32)
    engine = Engine(database, gateway, settings)
    interactive = InteractiveSessions(database, engine, settings)
    limiter = MemoryRateLimiter(settings.rate_limit_max_keys)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # Production schema changes are explicit through the provisioning command.
        if settings.app_env != "production":
            await asyncio.to_thread(database.migrate)
        else:
            # Verify schema and warm the SQL connection before accepting the first visitor.
            await asyncio.gather(
                *(asyncio.to_thread(database.ready) for _ in range(settings.database_pool_size))
            )

        async def maintenance() -> None:
            while True:
                await asyncio.sleep(60)
                try:
                    await asyncio.to_thread(database.purge_expired)
                except SQLAlchemyError:
                    pass  # Readiness reports storage health; cleanup retries next interval.

        cleanup = asyncio.create_task(maintenance())
        try:
            yield
        finally:
            cleanup.cancel()
            with suppress(asyncio.CancelledError):
                await cleanup
            await interactive.close()
            if isinstance(gateway, DeepSeekGateway):
                await gateway.close()
            database.engine.dispose()

    app = FastAPI(title="ScamMind", version="1.0.0", lifespan=lifespan)
    app.add_middleware(BodyLimitMiddleware, maximum=settings.max_body_bytes)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts)

    @app.exception_handler(SQLAlchemyError)
    async def database_error(request: Request, exc: SQLAlchemyError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"error": "storage_unavailable"})

    @app.exception_handler(Conflict)
    async def conflict(request: Request, exc: Conflict) -> JSONResponse:
        return JSONResponse(status_code=409, content={"error": "revision_or_request_conflict"})

    @app.exception_handler(QuotaExceeded)
    async def quota(request: Request, exc: QuotaExceeded) -> JSONResponse:
        return JSONResponse(status_code=429, content={"error": "quota_exceeded"})

    @app.exception_handler(InteractiveBusy)
    async def busy(request: Request, exc: InteractiveBusy) -> JSONResponse:
        return JSONResponse(
            status_code=503, content={"error": "service_busy"}, headers={"Retry-After": "5"}
        )

    @app.middleware("http")
    async def security(request: Request, call_next: RequestResponseEndpoint) -> Response:
        started = time.monotonic()
        request_id = secrets.token_hex(12)
        visitor, signed_cookie = visitor_identity(
            request.cookies.get("scammind_visitor", ""), cookie_secret
        )
        length = request.headers.get("content-length", "0")
        if not length.isdigit() or int(length) > settings.max_body_bytes:
            return JSONResponse(status_code=413, content={"error": "input_too_large"})
        if request.method in {"POST", "DELETE"}:
            origin = request.headers.get("origin")
            if origin and origin != str(request.base_url).rstrip("/"):
                return JSONResponse(status_code=403, content={"error": "origin_denied"})
            ip = request.client.host if request.client else "unknown"
            key = (
                "ip:" + hashlib.sha256(ip.encode()).hexdigest() + ":" + str(int(time.time() // 60))
            )
            try:
                if settings.rate_limit_backend == "memory":
                    limiter.charge(
                        [
                            (key, settings.rate_limit_ip_turns_per_minute),
                            (f"visitor:{visitor}", settings.rate_limit_user_turns_per_minute),
                        ]
                    )
                else:
                    await asyncio.to_thread(
                        database.charge_limits,
                        [
                            (key, 1, 0, settings.rate_limit_ip_turns_per_minute, 1),
                            (
                                f"visitor:{visitor}:{int(time.time() // 60)}",
                                1,
                                0,
                                settings.rate_limit_user_turns_per_minute,
                                1,
                            ),
                        ],
                    )
            except QuotaExceeded:
                return JSONResponse(
                    status_code=429,
                    content={"error": "quota_exceeded"},
                    headers={"Retry-After": "60"},
                )
            except SQLAlchemyError:
                return JSONResponse(status_code=503, content={"error": "storage_unavailable"})
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = (
            "public, max-age=0, must-revalidate"
            if request.url.path.startswith("/assets/") and response.status_code in {200, 304}
            else "no-store"
        )
        response.headers["X-Request-ID"] = request_id
        response.headers["Server-Timing"] = f"total;dur={(time.monotonic() - started) * 1000:.1f}"
        response.set_cookie(
            "scammind_visitor",
            signed_cookie,
            httponly=True,
            secure=settings.app_env == "production",
            samesite="strict",
            max_age=86400 * 7,
        )
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self'; script-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'"
        )
        if request.url.path == "/docs":
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "img-src 'self' data: https://fastapi.tiangolo.com; frame-ancestors 'none'"
            )
        if settings.app_env == "production":
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        return response

    async def owned(session_id: str, authorization: str = Header(default="")) -> State:
        try:
            token = authorization.removeprefix("Bearer ")
            cached = interactive.load(session_id, token)
            if cached is not None:
                return cached
            state = await asyncio.to_thread(database.load, session_id, token)
            try:
                await interactive.register(state, token)
            except QuotaExceeded:
                pass  # Reads remain available even when every cache slot is busy.
            return state
        except KeyError as exc:
            raise HTTPException(404, "session_unavailable") from exc

    def public(state: State) -> dict[str, Any]:
        result = state.model_dump(mode="json")
        if state.input.mode == "personal" or not state.input.partner_consent:
            result.pop("intelligence", None)
        return result

    def accepted(session_id: str, request_id: str) -> JSONResponse:
        location = f"/v1/sessions/{session_id}/requests/{request_id}"
        return JSONResponse(
            status_code=202,
            headers={"Preference-Applied": "respond-async", "Location": location},
            content={"status": "running", "request_id": request_id, "status_url": location},
        )

    @app.get("/health/live")
    async def live() -> dict[str, str]:
        return {"status": "live"}

    @app.get("/health/ready")
    async def ready() -> Any:
        try:
            await asyncio.to_thread(database.ready)
            ai_ready = await gateway.probe() if isinstance(gateway, DeepSeekGateway) else False
            if not ai_ready:
                return JSONResponse(
                    status_code=503, content={"database": "ready", "ai": "unavailable"}
                )
            return {
                "database": "ready",
                "ai": "ready",
            }
        except Exception:
            return JSONResponse(status_code=503, content={"database": "unavailable"})

    async_response: dict[int | str, dict[str, Any]] = {
        202: {"description": "Accepted with Prefer: respond-async; processing pending"}
    }

    async def start_session(payload: SessionInput, prefer: str, session_id: str = "") -> Any:
        if not payload.consent:
            raise HTTPException(422, "ai_processing_consent_required")
        if payload.mode == "personal" and (
            payload.transaction.mandatory_warning or payload.transaction.behavioral_anomaly
        ):
            raise HTTPException(422, "partner_fields_require_sandbox")
        state = State(input=payload, session_id=session_id) if session_id else State(input=payload)
        if payload.transaction.purpose:
            state.input.transaction.purpose = redact(payload.transaction.purpose)
            state.evidence.append(
                Evidence(
                    source_type="user_reported",
                    source_reference="transaction.purpose",
                    content=state.input.transaction.purpose,
                )
            )
        if prefer == "respond-async":
            _, token = interactive.create(state)
            return JSONResponse(
                status_code=202,
                headers={"Preference-Applied": "respond-async"},
                content={"state": public(state), "access_token": token, "persistence": "pending"},
            )
        token = await asyncio.to_thread(database.create, state)
        return {"state": public(state), "access_token": token}

    @app.post("/v1/sessions", status_code=201, responses=async_response)
    async def create(payload: SessionInput, prefer: str = Header(default="")) -> Any:
        if payload.partner_context is not None or payload.mode == "partner":
            raise HTTPException(403, "trusted_partner_context_requires_server_adapter")
        return await start_session(payload, prefer)

    async def partner_auth(x_partner_key: str = Header(default="")) -> None:
        expected = settings.partner_api_key.get_secret_value()
        if not expected:
            raise HTTPException(503, "partner_integration_not_configured")
        if not hmac.compare_digest(expected, x_partner_key):
            raise HTTPException(401, "partner_authentication_required")

    @app.post("/v1/partner/entry", response_model=EntryResult, dependencies=[Depends(partner_auth)])
    async def partner_entry(payload: EntryInput) -> EntryResult:
        payload.partner_context.source = "authenticated_partner"
        return resolve_entry(payload)

    @app.post(
        "/v1/partner/sessions",
        status_code=201,
        responses=async_response,
        dependencies=[Depends(partner_auth)],
    )
    async def partner_session(payload: SessionInput, prefer: str = Header(default="")) -> Any:
        if payload.partner_context is None:
            raise HTTPException(422, "partner_context_required")
        payload.mode = "partner"
        payload.partner_context.source = "authenticated_partner"
        payload.partner_context.warning_message = redact(payload.partner_context.warning_message)
        return await start_session(payload, prefer)

    if settings.demo_enabled:
        # Optional demo-only adapter. Core and authenticated partner routes do not import it.
        from .mock_partner import (
            DemoEntryInput,
            DemoOutcomeInput,
            DemoPaymentInput,
            DemoReviewInput,
            DemoSessionInput,
            MockPartnerAdapter,
            scenarios,
        )

        mock_partner = MockPartnerAdapter(cookie_secret)

        @app.get("/v1/demo/scenarios")
        async def demo_scenarios() -> dict[str, Any]:
            return {"source": "synthetic_partner_fixtures", "scenarios": scenarios()}

        @app.post("/v1/demo/entry")
        async def demo_entry(payload: DemoEntryInput) -> Any:
            try:
                return mock_partner.entry(payload)
            except ValueError as exc:
                raise HTTPException(422, "invalid_demo_entry_or_receipt") from exc

        @app.post("/v1/demo/sessions", status_code=201, responses=async_response)
        async def demo_session(payload: DemoSessionInput, prefer: str = Header(default="")) -> Any:
            session_id = identifier()
            try:
                value = mock_partner.reserve_session(payload, session_id)
            except ValueError as exc:
                raise HTTPException(422, "invalid_demo_consent_or_receipt") from exc
            try:
                return await start_session(value, prefer, session_id)
            except Exception:
                mock_partner.release_session(payload, session_id)
                raise

        @app.post("/v1/demo/payment-status")
        async def demo_payment_status(payload: DemoPaymentInput) -> Any:
            try:
                return mock_partner.status(payload)
            except ValueError as exc:
                raise HTTPException(409, "invalid_or_expired_demo_receipt") from exc

        @app.post("/v1/demo/payment-review")
        async def demo_payment_review(
            payload: DemoReviewInput, authorization: str = Header(default="")
        ) -> Any:
            state = None
            if payload.action == "end_optional_assistance" and payload.session_id:
                state = await owned(payload.session_id, authorization)
                state = await interactive.durable_state(
                    state, authorization.removeprefix("Bearer ")
                )
            try:
                return mock_partner.review(payload, state)
            except ValueError as exc:
                raise HTTPException(409, "demo_payment_control_not_satisfied") from exc

        @app.post("/v1/demo/payment-outcome")
        async def demo_outcome(
            payload: DemoOutcomeInput, authorization: str = Header(default="")
        ) -> Any:
            state = await owned(payload.session_id, authorization) if payload.session_id else None
            if state is not None:
                state = await interactive.durable_state(
                    state, authorization.removeprefix("Bearer ")
                )
            try:
                result = mock_partner.outcome(payload, state)
            except ValueError as exc:
                raise HTTPException(409, "demo_payment_control_not_satisfied") from exc
            if (
                state is not None
                and state.status == "active"
                and result["outcome"] not in {"partner_blocked", "partner_verification_required"}
            ):
                request_id = "outcome-" + result["attempt_reference"]
                await interactive.submit(
                    state,
                    authorization.removeprefix("Bearer "),
                    TurnInput(
                        revision=state.revision,
                        request_id=request_id,
                        end_session=True,
                    ),
                    outcome_text=result["outcome"],
                )
                result["outcome_status_url"] = (
                    f"/v1/sessions/{state.session_id}/requests/{request_id}"
                )
            return result

    @app.get("/v1/sessions/{session_id}")
    async def get_session(state: Annotated[State, Depends(owned)]) -> dict[str, Any]:
        return {"state": public(state)}

    @app.post("/v1/sessions/{session_id}/messages", responses=async_response)
    @app.post("/v1/sessions/{session_id}/evidence", responses=async_response)
    async def message(
        payload: TurnInput,
        state: Annotated[State, Depends(owned)],
        prefer: str = Header(default=""),
        authorization: str = Header(default=""),
    ) -> Any:
        # claim() also checks completed idempotency records before revision arbitration.
        minute = int(time.time() // 60)
        if settings.rate_limit_backend == "memory":
            limiter.charge(
                [(f"session:{state.session_id}", settings.rate_limit_user_turns_per_minute)]
            )
        else:
            await asyncio.to_thread(
                database.charge_counter,
                f"user:{state.session_id}:{minute}",
                1,
                0,
                settings.rate_limit_user_turns_per_minute,
                1,
            )
        token = authorization.removeprefix("Bearer ")
        if prefer == "respond-async":
            await interactive.submit(state, token, payload)
            return accepted(state.session_id, payload.request_id)
        state = await interactive.durable_state(state, token)
        result = await engine.turn(state, payload)
        result["state"] = public(State.model_validate(result["state"]))
        return result

    @app.get("/v1/sessions/{session_id}/assessment")
    async def assessment(state: Annotated[State, Depends(owned)]) -> dict[str, Any]:
        return {
            "decision": state.decision,
            "context_level": state.context_level,
            "response": state.response,
        }

    @app.get(
        "/v1/sessions/{session_id}/requests/{request_id}",
        responses={200: {"content": {"text/event-stream": {}}}},
    )
    async def request_status(
        request_id: str, state: Annotated[State, Depends(owned)], request: Request
    ) -> Any:
        if "text/event-stream" in request.headers.get("accept", ""):

            async def events() -> AsyncIterator[str]:
                previous = ""
                heartbeat = time.monotonic()
                while True:
                    value = interactive.status(state.session_id, request_id)
                    if value is None:
                        value = await asyncio.to_thread(
                            database.request_status, state.session_id, request_id
                        )
                    if value["status"] != "running":
                        if value.get("result"):
                            value["result"]["state"] = public(
                                State.model_validate(value["result"]["state"])
                            )
                        yield "event: done\ndata: " + json.dumps(value, ensure_ascii=False) + "\n\n"
                        return
                    draft = value.get("draft_text", "")
                    if draft and draft != previous:
                        previous = draft
                        yield (
                            "event: text\ndata: "
                            + json.dumps({"text": draft}, ensure_ascii=False)
                            + "\n\n"
                        )
                    if time.monotonic() - heartbeat > 5:
                        heartbeat = time.monotonic()
                        yield ": heartbeat\n\n"
                    await asyncio.sleep(0.1)

            return StreamingResponse(
                events(),
                media_type="text/event-stream",
                headers={"X-Accel-Buffering": "no", "Cache-Control": "no-store"},
            )
        result = interactive.status(state.session_id, request_id)
        if result is None:
            result = await asyncio.to_thread(database.request_status, state.session_id, request_id)
        if result.get("result"):
            result["result"]["state"] = public(State.model_validate(result["result"]["state"]))
        return result

    @app.get("/v1/sessions/{session_id}/timeline")
    async def timeline(state: Annotated[State, Depends(owned)]) -> dict[str, Any]:
        return {"timeline": state.timeline}

    @app.post("/v1/sessions/{session_id}/outcome", responses=async_response)
    async def outcome(
        payload: TurnInput,
        state: Annotated[State, Depends(owned)],
        prefer: str = Header(default=""),
        authorization: str = Header(default=""),
    ) -> Any:
        payload.end_session = True
        token = authorization.removeprefix("Bearer ")
        if prefer == "respond-async":
            await interactive.submit(state, token, payload, outcome_text=payload.text)
            return accepted(state.session_id, payload.request_id)
        state = await interactive.durable_state(state, token)
        state.outcome = redact(payload.text)
        result = await engine.turn(state, payload)
        result["state"] = public(State.model_validate(result["state"]))
        return result

    @app.delete("/v1/sessions/{session_id}", status_code=204)
    async def remove(state: Annotated[State, Depends(owned)]) -> None:
        await interactive.remove(state.session_id)

    @app.post("/v1/analyze")
    async def analyze(payload: AnalyzeInput) -> dict[str, Any]:
        if not payload.consent:
            raise HTTPException(422, "ai_processing_consent_required")
        state = State(input=SessionInput(consent=True))
        token = await asyncio.to_thread(database.create, state)
        turn = TurnInput.model_validate(payload.model_dump(exclude={"consent"}))
        result = await engine.turn(state, turn)
        result["state"] = public(State.model_validate(result["state"]))
        result["access_token"] = token
        return result

    root = Path(__file__).resolve().parents[1] / "web"
    if (root / "dist" / "index.html").is_file():
        root = root / "dist"
    app.mount("/assets", StaticFiles(directory=root), name="assets")

    @app.get("/", include_in_schema=False)
    @app.get("/protect", include_in_schema=False)
    @app.get("/sandbox", include_in_schema=False)
    @app.get("/developers", include_in_schema=False)
    async def index() -> FileResponse:
        return FileResponse(root / "index.html")

    app.add_middleware(RequestDeadlineMiddleware, timeout_seconds=settings.request_timeout_seconds)
    return app


app = create_app()
