"""CASE-R05: independent INPUT classifier, never a generator-output filter."""

import json

from scammind_contracts import Conversation, ModelConfiguration
from scammind_llm_providers import LLMProvider

from ..prompts import PromptLibrary
from ..requests import model_request
from ..schemas import SafetyAssessment


class SafetyFilter:
    def __init__(
        self, provider: LLMProvider, model: ModelConfiguration, prompts: PromptLibrary
    ) -> None:
        self._provider = provider
        self._model = model
        self._prompts = prompts

    async def assess(self, conversation: Conversation) -> SafetyAssessment:
        prompt = self._prompts.render(
            "safety_filter", output_schema_json=json.dumps(SafetyAssessment.model_json_schema())
        )
        return await self._provider.generate_structured(
            model_request(prompt, conversation, self._model), SafetyAssessment
        )
