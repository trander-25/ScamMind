from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import Field, model_validator
from scammind_contracts import ModelConfiguration

from .schemas import ResearchModel, Text


class RuntimeConfiguration(ResearchModel):
    mode: Literal["offline_mock"]
    provider: ModelConfiguration
    prompt_version: Text
    prompts: Text
    fixture: Text
    boundary_threshold: float = Field(ge=0, le=1, allow_inf_nan=False)
    reflection: bool

    @model_validator(mode="after")
    def fake_only(self) -> Self:
        if self.provider.provider_id != "fake":
            raise ValueError("offline runtime requires the shared fake provider")
        return self


def load_runtime(path: Path) -> RuntimeConfiguration:
    return RuntimeConfiguration.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
