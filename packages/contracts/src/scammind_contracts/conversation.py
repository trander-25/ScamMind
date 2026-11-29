"""Conversation content and verifiable references, without a scam taxonomy."""

from typing import Literal, Self

from pydantic import AwareDatetime, Field, field_validator, model_validator

from .base import Contract, Identifier, Text


class ConversationMessage(Contract):
    message_id: Identifier
    role: Literal["system", "user", "assistant"]
    content: Text
    created_at: AwareDatetime | None = None

    @field_validator("content")
    @classmethod
    def reject_blank_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("content must contain non-whitespace characters")
        return value


class Conversation(Contract):
    conversation_id: Identifier
    messages: tuple[ConversationMessage, ...] = ()

    @model_validator(mode="after")
    def validate_message_ids(self) -> Self:
        ids = [message.message_id for message in self.messages]
        if len(ids) != len(set(ids)):
            raise ValueError("message_id must be unique within a conversation")
        return self


class EvidenceReference(Contract):
    conversation_id: Identifier
    message_id: Identifier
    start_char: int | None = Field(default=None, ge=0, strict=True)
    end_char: int | None = Field(default=None, ge=1, strict=True)

    @model_validator(mode="after")
    def validate_span(self) -> Self:
        if (self.start_char is None) != (self.end_char is None):
            raise ValueError("start_char and end_char must be supplied together")
        if self.start_char is not None and self.end_char is not None:
            if self.end_char <= self.start_char:
                raise ValueError("end_char must be greater than start_char")
        return self

    def resolve(self, conversation: Conversation) -> str:
        """Resolve a Python Unicode [start, end) slice against the original message."""
        if conversation.conversation_id != self.conversation_id:
            raise ValueError("conversation_id does not match")
        for message in conversation.messages:
            if message.message_id == self.message_id:
                if self.start_char is None or self.end_char is None:
                    return message.content
                if self.end_char > len(message.content):
                    raise ValueError("evidence span exceeds message length")
                return message.content[self.start_char : self.end_char]
        raise ValueError("message_id does not exist in conversation")
