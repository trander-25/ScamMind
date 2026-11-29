import asyncio
import hashlib
import hmac
import secrets
import time

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from pipelines.scammind.storage import QuotaExceeded


class MemoryRateLimiter:
    """Atomic within the native worker; money/concurrency budgets remain in SQL."""

    def __init__(self, max_keys: int):
        self.max_keys = max_keys
        self.window = int(time.time() // 60)
        self.counts: dict[str, int] = {}

    def charge(self, limits: list[tuple[str, int]]) -> None:
        window = int(time.time() // 60)
        if window != self.window:
            self.window = window
            self.counts.clear()
        new_keys = {key for key, _ in limits if key not in self.counts}
        if len(self.counts) + len(new_keys) > self.max_keys:
            raise QuotaExceeded("rate limiter capacity reached")
        if any(self.counts.get(key, 0) >= maximum for key, maximum in limits):
            raise QuotaExceeded("rate limit reached")
        for key, _ in limits:
            self.counts[key] = self.counts.get(key, 0) + 1


class BodyLimitMiddleware:
    def __init__(self, app: ASGIApp, maximum: int):
        self.app = app
        self.maximum = maximum

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        chunks = []
        size = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body = message.get("body", b"")
            size += len(body)
            if size > self.maximum:
                await send(
                    {
                        "type": "http.response.start",
                        "status": 413,
                        "headers": [(b"content-type", b"application/json")],
                    }
                )
                await send({"type": "http.response.body", "body": b'{"error":"input_too_large"}'})
                return
            chunks.append(body)
            if not message.get("more_body", False):
                break
        consumed = False

        async def replay() -> Message:
            nonlocal consumed
            if consumed:
                return await receive()
            consumed = True
            return {"type": "http.request", "body": b"".join(chunks), "more_body": False}

        await self.app(scope, replay, send)


class RequestDeadlineMiddleware:
    def __init__(self, app: ASGIApp, timeout_seconds: float):
        self.app = app
        self.timeout_seconds = timeout_seconds

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope.get("path", "").startswith("/v1/"):
            await self.app(scope, receive, send)
            return
        started = False

        async def tracked_send(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            async with asyncio.timeout(self.timeout_seconds):
                await self.app(scope, receive, tracked_send)
        except TimeoutError:
            if not started:
                await send(
                    {
                        "type": "http.response.start",
                        "status": 504,
                        "headers": [
                            (b"content-type", b"application/json"),
                            (b"cache-control", b"no-store"),
                        ],
                    }
                )
                await send({"type": "http.response.body", "body": b'{"error":"request_timeout"}'})


def visitor_identity(cookie: str, secret: bytes) -> tuple[str, str]:
    identifier, _, signature = cookie.partition(".")
    if len(identifier) != 32 or not hmac.compare_digest(
        hmac.new(secret, identifier.encode(), hashlib.sha256).hexdigest(), signature
    ):
        identifier = secrets.token_hex(16)
    signed = hmac.new(secret, identifier.encode(), hashlib.sha256).hexdigest()
    return identifier, identifier + "." + signed
