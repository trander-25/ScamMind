from typing import Any

import pytest
from pydantic import BaseModel, ValidationError
from scammind_contracts import (
    Conversation,
    ConversationMessage,
    EvidenceReference,
    ModelConfiguration,
    ModelRequest,
    ModelResponse,
)


@pytest.mark.parametrize(
    ("contract", "payload"),
    [
        (
            ConversationMessage,
            {"message_id": "m1", "role": "user", "content": "Xin chào"},
        ),
        (Conversation, {"conversation_id": "c1", "messages": []}),
        (EvidenceReference, {"conversation_id": "c1", "message_id": "m1"}),
        (ModelConfiguration, {"provider_id": "fake", "model_id": "fixture-model"}),
        (
            ModelRequest,
            {
                "request_id": "r1",
                "messages": [{"message_id": "m1", "role": "user", "content": "Xin chào"}],
                "configuration": {"provider_id": "fake", "model_id": "fixture-model"},
            },
        ),
        (
            ModelResponse,
            {"request_id": "r1", "provider_id": "fake", "model_id": "fixture-model", "content": ""},
        ),
    ],
)
def test_contract_json_round_trip_and_schema(
    contract: type[BaseModel], payload: dict[str, Any]
) -> None:
    instance = contract.model_validate(payload)
    assert contract.model_validate_json(instance.model_dump_json()) == instance
    assert contract.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError, match="Extra inputs"):
        contract.model_validate({**payload, "unexpected_field": "reject"})


@pytest.mark.parametrize(
    "overrides",
    [
        {"message_id": "  "},
        {"content": "\n\t "},
        {"content": 123},
        {"role": "unknown"},
        {"created_at": "2026-11-28T10:00:00"},
    ],
)
def test_invalid_message_is_rejected(overrides: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ConversationMessage.model_validate(
            {"message_id": "m1", "role": "user", "content": "hello", **overrides}
        )


def test_content_preserves_offsets_and_timezone() -> None:
    message = ConversationMessage.model_validate(
        {
            "message_id": " m1 ",
            "role": "user",
            "content": "  Xin chào 👋",
            "created_at": "2026-11-28T10:00:00+07:00",
        }
    )
    assert message.message_id == "m1"
    assert message.content == "  Xin chào 👋"
    assert message.created_at is not None and message.created_at.utcoffset() is not None
    with pytest.raises(ValidationError, match="frozen"):
        message.content = "modified"  # type: ignore[misc]  # Exercise runtime frozen validation.


def test_duplicate_message_ids_are_rejected() -> None:
    message = ConversationMessage(message_id="m1", role="user", content="hello")
    with pytest.raises(ValidationError, match="unique"):
        Conversation(conversation_id="c1", messages=(message, message))


@pytest.mark.parametrize(
    "span",
    [
        {"start_char": 0},
        {"end_char": 1},
        {"start_char": -1, "end_char": 1},
        {"start_char": 2, "end_char": 2},
        {"start_char": 3, "end_char": 2},
        {"start_char": True, "end_char": 2},
    ],
)
def test_invalid_evidence_span_is_rejected(span: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        EvidenceReference.model_validate({"conversation_id": "c1", "message_id": "m1", **span})


def test_evidence_resolves_original_unicode_text() -> None:
    conversation = Conversation(
        conversation_id="c1",
        messages=(ConversationMessage(message_id="m1", role="user", content="👋 chào"),),
    )
    reference = EvidenceReference(conversation_id="c1", message_id="m1", start_char=2, end_char=6)
    assert reference.resolve(conversation) == "chào"
    assert (
        EvidenceReference(conversation_id="c1", message_id="m1").resolve(conversation) == "👋 chào"
    )


@pytest.mark.parametrize(
    "reference",
    [
        EvidenceReference(conversation_id="wrong", message_id="m1"),
        EvidenceReference(conversation_id="c1", message_id="missing"),
        EvidenceReference(conversation_id="c1", message_id="m1", start_char=0, end_char=999),
    ],
)
def test_dangling_evidence_cannot_resolve(reference: EvidenceReference) -> None:
    conversation = Conversation(
        conversation_id="c1",
        messages=(ConversationMessage(message_id="m1", role="user", content="hello"),),
    )
    with pytest.raises(ValueError):
        reference.resolve(conversation)


@pytest.mark.parametrize(
    "overrides",
    [
        {"provider_id": " "},
        {"model_id": ""},
        {"temperature": -0.1},
        {"temperature": 2.1},
        {"temperature": float("nan")},
        {"temperature": float("inf")},
        {"temperature": "0.5"},
        {"max_output_tokens": 0},
        {"max_output_tokens": True},
        {"max_output_tokens": 1.5},
    ],
)
def test_invalid_model_configuration_is_rejected(overrides: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ModelConfiguration.model_validate(
            {"provider_id": "fake", "model_id": "fixture-model", **overrides}
        )


def test_generation_requires_messages(configuration: ModelConfiguration) -> None:
    assert Conversation(conversation_id="no-context").messages == ()
    with pytest.raises(ValidationError):
        ModelRequest(request_id="r1", messages=(), configuration=configuration)
