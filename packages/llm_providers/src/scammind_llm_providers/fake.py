"""Scripted FIFO responses for offline development, never scam intelligence."""

from collections import deque
from collections.abc import Iterable

from scammind_contracts import ModelRequest, ModelResponse

from .protocol import OutputT


class FakeResponseExhausted(RuntimeError):
    """No scripted response remains; tests must declare their expected calls."""


class FakeLLMProvider:
    def __init__(self, responses: Iterable[str]) -> None:
        self._responses = deque(responses)
        self._requests: list[ModelRequest] = []

    @property
    def requests(self) -> tuple[ModelRequest, ...]:
        return tuple(self._requests)

    async def generate(self, request: ModelRequest) -> ModelResponse:
        if request.configuration.provider_id != "fake":
            raise ValueError("FakeLLMProvider only accepts provider_id='fake'")
        if not self._responses:
            raise FakeResponseExhausted("No scripted fake response remains")
        self._requests.append(request)
        return ModelResponse(
            request_id=request.request_id,
            provider_id="fake",
            model_id=request.configuration.model_id,
            content=self._responses.popleft(),
        )

    async def generate_structured(self, request: ModelRequest, schema: type[OutputT]) -> OutputT:
        response = await self.generate(request)
        return schema.model_validate_json(response.content)
