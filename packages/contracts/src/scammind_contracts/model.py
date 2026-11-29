"""Small text-generation contracts; vendor options stay in future adapters."""

from pydantic import Field

from .base import Contract, Identifier
from .conversation import ConversationMessage


class ModelConfiguration(Contract):
    provider_id: Identifier
    model_id: Identifier
    temperature: float | None = Field(default=None, ge=0, le=2, allow_inf_nan=False, strict=True)
    max_output_tokens: int | None = Field(default=None, gt=0, strict=True)


class ModelRequest(Contract):
    request_id: Identifier
    messages: tuple[ConversationMessage, ...] = Field(min_length=1)
    configuration: ModelConfiguration


class ModelResponse(Contract):
    request_id: Identifier
    provider_id: Identifier
    model_id: Identifier
    content: str = Field(strict=True)
