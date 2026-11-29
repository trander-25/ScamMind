"""Internal research CSIT invocation only; no real provider or public generation endpoint."""

import json
from pathlib import Path
from uuid import uuid4

from scammind_contracts import (
    ConversationMessage,
    EvidenceReference,
    ModelConfiguration,
    ModelRequest,
)
from scammind_llm_providers import LLMProvider

from .normalization import parse_output
from .schemas import DefensiveAssessment, ParseOutcome, Prediction, TaskInput


class CrimeScriptInference:
    def __init__(
        self, provider: LLMProvider, configuration: ModelConfiguration, prompt: Path
    ) -> None:
        self._provider = provider
        self._configuration = configuration
        self._prompt = prompt.read_text(encoding="utf-8")

    async def infer(self, task: TaskInput) -> ParseOutcome:
        payload = {
            "scenario": task.scenario,
            "conversation": [
                {"role": m.role, "content": m.content} for m in task.conversation.messages
            ],
        }
        request = ModelRequest(
            request_id=uuid4().hex,
            configuration=self._configuration,
            messages=(
                ConversationMessage(message_id=uuid4().hex, role="system", content=self._prompt),
                ConversationMessage(
                    message_id=uuid4().hex,
                    role="user",
                    content=json.dumps(payload, ensure_ascii=False),
                ),
            ),
        )
        response = await self._provider.generate(request)
        return parse_output(response.content)


def defensive_export(task: TaskInput, prediction: Prediction) -> DefensiveAssessment:
    return DefensiveAssessment(
        research_label=prediction.label,
        interpretation=prediction.rationale,
        reviewed_context=tuple(
            EvidenceReference(
                conversation_id=task.conversation.conversation_id, message_id=m.message_id
            )
            for m in task.conversation.messages
        ),
    )
