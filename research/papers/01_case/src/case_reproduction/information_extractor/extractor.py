"""CASE-R08: schema-guided extraction with explicitly synthetic project ICL assets."""

import json
from pathlib import Path
from typing import Literal

from scammind_contracts import ModelConfiguration
from scammind_llm_providers import LLMProvider

from ..prompts import PromptLibrary
from ..requests import model_request
from ..schemas import CaseIntelligence, CaseModel, ConversationTranscript
from .validation import validate_extraction


class InContextExample(CaseModel):
    conversation: list[dict[str, str]]
    output: CaseIntelligence


class ExampleBundle(CaseModel):
    data_origin: Literal["synthetic_fixture"]
    examples: tuple[InContextExample, ...]


class InformationExtractor:
    def __init__(
        self,
        provider: LLMProvider,
        model: ModelConfiguration,
        prompts: PromptLibrary,
        examples_path: Path,
        *,
        max_summary_words: int | None = None,
    ) -> None:
        self._provider = provider
        self._model = model
        self._prompts = prompts
        self._examples = ExampleBundle.model_validate_json(
            examples_path.read_text(encoding="utf-8")
        )
        self._word_limit = max_summary_words

    async def extract(self, transcript: ConversationTranscript) -> CaseIntelligence:
        examples = [
            {"conversation": item.conversation, "output": item.output.model_dump(exclude_none=True)}
            for item in self._examples.examples
        ]
        prompt = self._prompts.render(
            "information_extractor",
            output_schema_json=json.dumps(CaseIntelligence.model_json_schema()),
            examples_json=json.dumps(examples, ensure_ascii=False),
        )
        # A fresh request contains the complete transcript, never an earlier prompt's hidden state.
        output = await self._provider.generate_structured(
            model_request(prompt, transcript.conversation, self._model), CaseIntelligence
        )
        return validate_extraction(output, max_summary_words=self._word_limit)
