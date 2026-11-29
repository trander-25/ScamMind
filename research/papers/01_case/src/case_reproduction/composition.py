"""Offline composition root; consumers use interfaces, never choose a provider internally."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import Field
from scammind_llm_providers import FakeLLMProvider

from .configuration import RuntimeConfiguration, load_configuration
from .conversational_agent import ConversationalAgent, DecisionLogic, Generator, SafetyFilter
from .information_extractor import InformationExtractor
from .pipeline import CasePipeline
from .prompts import PromptLibrary
from .schemas import CaseIntelligence, CaseModel, NonBlank, SafetyAssessment
from .storage import InMemoryCaseStore


class OfflineFixture(CaseModel):
    data_origin: Literal["synthetic_fixture"]
    session_id: NonBlank
    user_inputs: tuple[NonBlank, ...] = Field(min_length=1)
    generator_responses: tuple[str, ...]
    safety_responses: tuple[SafetyAssessment, ...]
    extractor_responses: tuple[CaseIntelligence, ...]


@dataclass(frozen=True)
class OfflineRuntime:
    configuration: RuntimeConfiguration
    agent: ConversationalAgent
    pipeline: CasePipeline
    store: InMemoryCaseStore
    generator_provider: FakeLLMProvider
    safety_provider: FakeLLMProvider
    extractor_provider: FakeLLMProvider


def build_offline(config_path: Path, fixture: OfflineFixture) -> OfflineRuntime:
    config = load_configuration(config_path)
    base = config_path.resolve().parent
    prompts = PromptLibrary(base / config.prompt_manifest, config.prompt_version)
    generator_provider = FakeLLMProvider(fixture.generator_responses)
    safety_provider = FakeLLMProvider(item.model_dump_json() for item in fixture.safety_responses)
    extractor_provider = FakeLLMProvider(
        item.model_dump_json(exclude_none=True) for item in fixture.extractor_responses
    )
    store = InMemoryCaseStore()
    agent = ConversationalAgent(
        Generator(
            generator_provider, config.models.generator, prompts, config.session.termination_token
        ),
        SafetyFilter(safety_provider, config.models.safety_filter, prompts),
        DecisionLogic(config.session),
        store,
    )
    extractor = InformationExtractor(
        extractor_provider,
        config.models.information_extractor,
        prompts,
        base / config.in_context_examples,
        max_summary_words=config.processing.max_summary_words,
    )
    return OfflineRuntime(
        config,
        agent,
        CasePipeline(
            store,
            extractor,
            store,
            batch_size=config.processing.batch_size,
            extraction_origin="fake_scripted",
        ),
        store,
        generator_provider,
        safety_provider,
        extractor_provider,
    )
