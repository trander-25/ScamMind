"""Inject this protocol into consumers instead of constructing a vendor client."""

from typing import Protocol, TypeVar

from pydantic import BaseModel
from scammind_contracts import ModelRequest, ModelResponse

OutputT = TypeVar("OutputT", bound=BaseModel)


class LLMProvider(Protocol):
    async def generate(self, request: ModelRequest) -> ModelResponse:
        """Generate one text response; implementations must preserve request_id."""
        ...

    async def generate_structured(self, request: ModelRequest, schema: type[OutputT]) -> OutputT:
        """Return validated output or raise; never silently repair invalid data."""
        ...
