import asyncio
import json
import random
import re
import time
from collections.abc import Callable
from contextvars import ContextVar
from typing import Any, TypeVar, cast

import httpx
from pydantic import BaseModel, ValidationError
from scammind_contracts import ModelRequest, ModelResponse

from .config import Settings
from .safety import redact
from .storage import Store

OutputT = TypeVar("OutputT", bound=BaseModel)
turn_calls: ContextVar[int] = ContextVar("turn_calls", default=0)
provider_metrics: ContextVar[dict[str, int | float]] = ContextVar("provider_metrics")


class ProviderUnavailable(Exception):
    def __init__(self, message: str, code: str = "provider_unavailable"):
        super().__init__(message)
        self.code = code


def message_prefix(content: str) -> str:
    """Decode a partial JSON message string without exposing other structured fields."""
    match = re.match(r'\s*\{\s*"message"\s*:\s*(")', content)
    if match is None:
        return ""
    fragment = content[match.start(1) :]
    decoder = json.JSONDecoder()
    try:
        value, _ = decoder.raw_decode(fragment)
        return value if isinstance(value, str) else ""
    except ValueError:
        for trim in range(6):
            try:
                return str(json.loads((fragment[:-trim] if trim else fragment) + '"'))
            except ValueError:
                continue
    return ""


class DeepSeekGateway:
    def __init__(self, settings: Settings, store: Store):
        self.settings = settings
        self.store = store
        self.semaphore = asyncio.Semaphore(settings.llm_max_concurrent_requests)
        self.probe_at = 0.0
        self.probe_ready = False
        self.accounting_tasks: set[asyncio.Task[None]] = set()
        self.accounting_failures = 0
        self.output_adjustments: dict[str, list[str]] = {}
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(settings.deepseek_timeout_seconds, connect=5, pool=5),
            limits=httpx.Limits(
                max_connections=settings.llm_max_concurrent_requests,
                max_keepalive_connections=settings.llm_max_concurrent_requests,
            ),
        )

    async def close(self) -> None:
        await self.flush_accounting()
        await self.client.aclose()

    async def flush_accounting(self) -> None:
        if self.accounting_tasks:
            await asyncio.gather(*list(self.accounting_tasks), return_exceptions=True)

    def settle_later(
        self, reservation: str, input_tokens: int, output_tokens: int, cost: float
    ) -> None:
        task = asyncio.create_task(
            asyncio.to_thread(self.store.settle, reservation, input_tokens, output_tokens, cost)
        )
        self.accounting_tasks.add(task)

        def complete(task: asyncio.Task[None]) -> None:
            self.accounting_tasks.discard(task)
            if task.cancelled() or task.exception() is not None:
                self.accounting_failures += 1

        task.add_done_callback(complete)

    async def probe(self) -> bool:
        if time.monotonic() - self.probe_at < 60:
            return self.probe_ready
        self.probe_at = time.monotonic()
        try:
            response = await self.client.get(
                self.settings.deepseek_base_url.rstrip("/") + "/models",
                headers={
                    "Authorization": "Bearer " + self.settings.deepseek_api_key.get_secret_value()
                },
                timeout=5,
            )
            self.probe_ready = response.status_code == 200 and any(
                model["id"] == self.settings.deepseek_model
                for model in response.json().get("data", [])
            )
        except (httpx.HTTPError, ValueError, KeyError):
            self.probe_ready = False
        return self.probe_ready

    async def generate(self, request: ModelRequest) -> ModelResponse:
        content = await self.complete(
            request.request_id.split(":")[0],
            [{"role": m.role, "content": m.content} for m in request.messages],
            request.configuration.max_output_tokens or 768,
        )
        return ModelResponse(
            request_id=request.request_id,
            provider_id="deepseek",
            model_id=self.settings.deepseek_model,
            content=content,
        )

    async def generate_structured(self, request: ModelRequest, schema: type[OutputT]) -> OutputT:
        response = await self.generate(request)
        return self.validate_output(request.request_id, response.content, schema)

    def validate_output(self, request_id: str, content: str, schema: type[OutputT]) -> OutputT:
        """Adapt surplus model metadata explicitly; never repair facts, enums or missing fields."""
        try:
            return schema.model_validate_json(content)
        except ValidationError as exc:
            errors = exc.errors(include_input=False, include_context=False)
            if not errors or any(item["type"] != "extra_forbidden" for item in errors):
                raise
            data = json.loads(content)
            paths = []
            for item in errors:
                path = item["loc"]
                parent = data
                for key in path[:-1]:
                    parent = parent[key]
                parent.pop(path[-1])
                paths.append(redact(".".join(map(str, path)))[:200])
            result = schema.model_validate(data)
            self.output_adjustments[request_id] = paths
            return result

    async def generate_structured_stream(
        self, request: ModelRequest, schema: type[OutputT], on_text: Callable[[str], None]
    ) -> OutputT:
        last = ""

        def publish(raw: str) -> None:
            nonlocal last
            text = message_prefix(raw)
            if text and text != last:
                last = text
                on_text(text)

        content = await self.complete(
            request.request_id.split(":")[0],
            [{"role": m.role, "content": m.content} for m in request.messages],
            request.configuration.max_output_tokens or 768,
            publish,
        )
        return self.validate_output(request.request_id, content, schema)

    async def _send(
        self,
        messages: list[dict[str, str]],
        max_tokens: int,
        on_chunk: Callable[[str], None] | None,
    ) -> dict[str, Any]:
        url = self.settings.deepseek_base_url.rstrip("/") + "/chat/completions"
        headers = {"Authorization": "Bearer " + self.settings.deepseek_api_key.get_secret_value()}
        body = {
            "model": self.settings.deepseek_model,
            "messages": messages,
            "thinking": {"type": "disabled"},
            "max_tokens": max_tokens,
            "response_format": {"type": "json_object"},
        }
        if on_chunk is None:
            response = await self.client.post(url, headers=headers, json=body)
            response.raise_for_status()
            return cast(dict[str, Any], response.json())
        body.update(stream=True, stream_options={"include_usage": True})
        content, finish, usage = "", None, None
        async with self.client.stream("POST", url, headers=headers, json=body) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                chunk = json.loads(data)
                if chunk.get("usage") is not None:
                    usage = chunk["usage"]
                for choice in chunk.get("choices", []):
                    content += choice.get("delta", {}).get("content") or ""
                    finish = choice.get("finish_reason") or finish
                on_chunk(content)
        return {
            "choices": [{"message": {"content": content}, "finish_reason": finish}],
            "usage": usage,
        }

    async def complete(
        self,
        session_id: str,
        messages: list[dict[str, str]],
        max_tokens: int,
        on_chunk: Callable[[str], None] | None = None,
    ) -> str:
        provider_metrics.set({})
        if not self.settings.deepseek_api_key.get_secret_value():
            raise ProviderUnavailable("AI chưa được cấu hình.")
        serialized = json.dumps(messages, ensure_ascii=False)
        # UTF-8 bytes provide a deliberately conservative bound before sending.
        bound = len(serialized.encode("utf-8"))
        if bound > self.settings.llm_max_input_bytes:
            raise ProviderUnavailable(
                "Ngữ cảnh vượt giới hạn. Hãy rút gọn thông tin hoặc mở phiên mới.", "context_limit"
            )
        maximum = (
            bound * self.settings.llm_input_usd_per_million
            + max_tokens * self.settings.llm_output_usd_per_million
        ) / 1_000_000
        async with self.semaphore:
            for attempt in range(self.settings.llm_max_retries + 1):
                if turn_calls.get() >= self.settings.llm_max_calls_per_turn:
                    raise ProviderUnavailable("Đã đạt giới hạn xử lý của lượt này.")
                turn_calls.set(turn_calls.get() + 1)
                reserve_started = time.monotonic()
                reservation = await asyncio.to_thread(
                    self.store.reserve,
                    session_id,
                    self.settings.deepseek_model,
                    maximum,
                    self.settings,
                )
                provider_metrics.get()["reserve_seconds"] = round(
                    time.monotonic() - reserve_started, 3
                )
                try:
                    http_started = time.monotonic()
                    async with asyncio.timeout(self.settings.deepseek_timeout_seconds):
                        payload = await self._send(messages, max_tokens, on_chunk)
                    provider_metrics.get()["provider_seconds"] = round(
                        time.monotonic() - http_started, 3
                    )
                    provider_metrics.get()["input_bytes"] = bound
                    if not isinstance(payload, dict):
                        raise ValueError("invalid provider payload")
                    tokens = payload.get("usage")
                    known_usage = isinstance(tokens, dict) and all(
                        isinstance(tokens.get(key), int) and tokens[key] >= 0
                        for key in ("prompt_tokens", "completion_tokens")
                    )
                    if known_usage:
                        assert isinstance(tokens, dict)
                        input_tokens = tokens["prompt_tokens"]
                        output_tokens = tokens["completion_tokens"]
                        for key in (
                            "prompt_tokens",
                            "completion_tokens",
                            "prompt_cache_hit_tokens",
                            "prompt_cache_miss_tokens",
                        ):
                            if isinstance(tokens.get(key), int) and tokens[key] >= 0:
                                provider_metrics.get()[key] = tokens[key]
                        cost = (
                            input_tokens * self.settings.llm_input_usd_per_million
                            + output_tokens * self.settings.llm_output_usd_per_million
                        ) / 1_000_000
                        self.settle_later(reservation, input_tokens, output_tokens, cost)
                    choice = payload["choices"][0]
                    content = choice["message"]["content"]
                    if (
                        choice.get("finish_reason") != "stop"
                        or not isinstance(content, str)
                        or not content.strip()
                    ):
                        raise ProviderUnavailable(
                            "AI trả về nội dung chưa hoàn chỉnh.", "incomplete_output"
                        )
                    if not known_usage:
                        await asyncio.to_thread(self.store.complete_unknown, reservation)
                    return str(content)
                except (
                    httpx.HTTPError,
                    KeyError,
                    IndexError,
                    AttributeError,
                    ValueError,
                    TypeError,
                    TimeoutError,
                ) as exc:
                    uncertain = (
                        not isinstance(exc, httpx.HTTPStatusError)
                        or exc.response.status_code >= 500
                    )
                    await asyncio.to_thread(self.store.failed, reservation, uncertain)
                    if (
                        isinstance(exc, httpx.HTTPStatusError)
                        and (exc.response.status_code == 429 or exc.response.status_code >= 500)
                        and attempt < self.settings.llm_max_retries
                        and on_chunk is None
                    ):
                        await asyncio.sleep(0.5 * (2**attempt) + random.random() * 0.3)
                        continue
                    raise ProviderUnavailable(
                        "AI tạm thời không khả dụng. Vui lòng thử lại sau.",
                        "provider_timeout"
                        if isinstance(exc, (TimeoutError, httpx.TimeoutException))
                        else "provider_http_" + str(exc.response.status_code)
                        if isinstance(exc, httpx.HTTPStatusError)
                        else "provider_payload_error",
                    ) from exc
                except asyncio.CancelledError:
                    await asyncio.shield(asyncio.to_thread(self.store.failed, reservation))
                    raise
        raise ProviderUnavailable("AI vượt giới hạn thử lại.")
