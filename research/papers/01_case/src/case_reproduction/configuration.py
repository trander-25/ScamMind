"""Explicit project runtime configuration, distinct from paper_reference.yaml."""

from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import Field, model_validator
from scammind_contracts import ModelConfiguration

from .schemas import CaseModel, NonBlank


class ComponentModels(CaseModel):
    generator: ModelConfiguration
    safety_filter: ModelConfiguration
    information_extractor: ModelConfiguration


class SessionSettings(CaseModel):
    max_user_turns: int = Field(gt=0, strict=True)
    termination_token: NonBlank
    termination_response: NonBlank
    unsafe_response: NonBlank
    error_response: NonBlank


class ProcessingSettings(CaseModel):
    mode: Literal["async_batch"]
    batch_size: int = Field(gt=0, strict=True)
    max_summary_words: int | None = Field(default=None, gt=0, strict=True)


class RuntimeConfiguration(CaseModel):
    mode: Literal["offline"]
    models: ComponentModels
    prompt_manifest: NonBlank
    prompt_version: NonBlank
    in_context_examples: NonBlank
    storage_backend: Literal["memory"]
    schema_profile: Literal["published_subset_open"]
    session: SessionSettings
    processing: ProcessingSettings

    @model_validator(mode="after")
    def validate_offline_providers(self) -> Self:
        for model in (
            self.models.generator,
            self.models.safety_filter,
            self.models.information_extractor,
        ):
            if model.provider_id != "fake":
                raise ValueError("offline configuration only accepts fake providers")
        return self


def load_configuration(path: Path) -> RuntimeConfiguration:
    return RuntimeConfiguration.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
