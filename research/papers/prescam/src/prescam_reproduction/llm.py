"""Provider injection for defensive extraction and numeric scoring; no vendor client."""

import json
import re
from pathlib import Path
from typing import TypeVar
from uuid import uuid4

from pydantic import BaseModel
from scammind_contracts import (
    ConversationMessage,
    EvidenceReference,
    ModelConfiguration,
    ModelRequest,
)
from scammind_llm_providers import LLMProvider

from .ingestion import unique_json_object
from .schemas import ObservedPrefix, ResearchModel, TerminationPrediction, UnitScore

Output = TypeVar("Output", bound=BaseModel)


class JsonProvider:
    def __init__(self, provider: LLMProvider, model: ModelConfiguration, prompts: Path) -> None:
        self.provider, self.model, self.prompts = provider, model, prompts
        self._prompts = {p.stem: p.read_text(encoding="utf-8") for p in prompts.glob("*.md")}

    async def text(self, prompt_id: str, payload: dict[str, object]) -> str:
        prompt = self._prompts[prompt_id]
        result = await self.provider.generate(
            ModelRequest(
                request_id=uuid4().hex,
                configuration=self.model,
                messages=(
                    ConversationMessage(message_id="instructions", role="system", content=prompt),
                    ConversationMessage(
                        message_id="observations",
                        role="user",
                        content=json.dumps(payload, ensure_ascii=False),
                    ),
                ),
            )
        )
        return result.content

    async def structured(
        self, prompt_id: str, payload: dict[str, object], schema: type[Output]
    ) -> Output:
        raw = await self.text(prompt_id, payload)
        # A single JSON document; no substring extraction or silent repair.
        return schema.model_validate(json.loads(raw, object_pairs_hook=unique_json_object))


def parse_extraction(text: str) -> bool:
    match = re.fullmatch(r"\s*RESULT:\s*(YES|NO)\s*", text)
    if match is None:
        raise ValueError("invalid extraction output, expected RESULT: YES or RESULT: NO")
    return match[1] == "YES"


class RiskScore(ResearchModel):
    risk_score: UnitScore


class ProviderTerminationScorer:
    def __init__(self, adapter: JsonProvider) -> None:
        self.adapter = adapter

    async def predict(self, prefix: ObservedPrefix) -> TerminationPrediction:
        if not prefix.conversation.messages:
            return TerminationPrediction(
                report_id=prefix.report_id,
                score=None,
                status="insufficient_context",
                model_id=self.adapter.model.model_id,
            )
        try:
            result = await self.adapter.structured(
                "termination",
                {
                    "context": [
                        {"role": m.role, "content": m.content} for m in prefix.conversation.messages
                    ]
                },
                RiskScore,
            )
        except (ValueError, TypeError):
            return TerminationPrediction(
                report_id=prefix.report_id,
                score=None,
                status="invalid_output",
                model_id=self.adapter.model.model_id,
            )
        return TerminationPrediction(
            report_id=prefix.report_id,
            score=result.risk_score,
            status="predicted",
            model_id=self.adapter.model.model_id,
            evidence=tuple(
                EvidenceReference(
                    conversation_id=prefix.conversation.conversation_id, message_id=m.message_id
                )
                for m in prefix.conversation.messages
            ),
        )
