from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import Field, model_validator
from scammind_contracts import ModelConfiguration

from .schemas import ResearchModel, Text


class ResearchConfiguration(ResearchModel):
    mode: Literal["offline_mock"]
    model: ModelConfiguration
    prompt_version: Text
    csit_prompt: Text
    judge_prompt: Text
    fixture: Text
    judge_scores: tuple[float, ...] = Field(min_length=2, max_length=2)
    result_origin: Literal["MOCK_RESULT"]

    @model_validator(mode="after")
    def validate_offline(self) -> Self:
        if self.model.provider_id != "fake" or any(not 0 <= s <= 1 for s in self.judge_scores):
            raise ValueError(
                "offline config needs fake provider and two valid scripted judge scores"
            )
        return self


def load_configuration(path: Path) -> ResearchConfiguration:
    return ResearchConfiguration.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
