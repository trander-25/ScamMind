"""Shared-contract mapping, kept local because CASE owns the payload semantics."""

import json
from uuid import uuid4

from scammind_contracts import Conversation, ConversationMessage, ModelConfiguration, ModelRequest

from .schemas import conversation_payload


def model_request(
    system_prompt: str, conversation: Conversation, configuration: ModelConfiguration
) -> ModelRequest:
    return ModelRequest(
        request_id=uuid4().hex,
        configuration=configuration,
        messages=(
            ConversationMessage(message_id=uuid4().hex, role="system", content=system_prompt),
            ConversationMessage(
                message_id=uuid4().hex,
                role="user",
                content=json.dumps(
                    {"conversation": conversation_payload(conversation)}, ensure_ascii=False
                ),
            ),
        ),
    )
