"""CASE-R03: model selection and prompt assets are injected."""

from scammind_contracts import Conversation, ModelConfiguration
from scammind_llm_providers import LLMProvider

from ..prompts import PromptLibrary
from ..requests import model_request


class Generator:
    def __init__(
        self,
        provider: LLMProvider,
        model: ModelConfiguration,
        prompts: PromptLibrary,
        termination_token: str,
    ) -> None:
        self._provider = provider
        self._model = model
        self._prompts = prompts
        self._token = termination_token

    async def generate(self, conversation: Conversation) -> str:
        prompt = self._prompts.render("generator", termination_token=self._token)
        response = await self._provider.generate(model_request(prompt, conversation, self._model))
        return response.content
