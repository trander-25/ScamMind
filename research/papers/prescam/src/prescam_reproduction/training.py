"""Typed model plans/dry-run; fitting requires an explicit call and authorized data."""

from importlib.util import find_spec
from pathlib import Path
from typing import Literal, Self

import yaml
from pydantic import Field, JsonValue, model_validator

from .models import Method
from .schemas import ResearchModel, Text


class ModelPlan(ResearchModel):
    method: Method
    representation: Literal[
        "position", "tfidf", "word_tokens", "round_embeddings", "pretrained_tokens"
    ]
    source: Text
    parameters: dict[str, JsonValue]
    epochs: int | None = Field(ge=1)
    batch_size: int | None = Field(ge=1)
    learning_rate: float | None = Field(gt=0, allow_inf_nan=False)
    random_seed: int | None


class TrainingPlan(ResearchModel):
    provenance: Literal["paper_reference_with_explicit_code_supplements"]
    models: tuple[ModelPlan, ...]
    optimizer: Text
    weight_decay: float = Field(ge=0)
    gradient_clip_norm: float = Field(gt=0)
    scheduler: Text
    model_selection: Literal["lowest_training_loss"]
    hardware: str | None

    @model_validator(mode="after")
    def unique_methods(self) -> Self:
        if len({m.method for m in self.models}) != len(self.models):
            raise ValueError("duplicate model plan")
        return self


def training_dry_run(path: Path) -> dict[str, object]:
    config = TrainingPlan.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    return {
        "operation": "configuration_validation_only",
        "status": "PLAN_VALIDATED_NOT_EXECUTED",
        "model_methods": [m.method for m in config.models],
        "missing_paper_seeds": [m.method for m in config.models if m.random_seed is None],
        "optional_dependencies_present": {
            m: find_spec(m) is not None for m in ["sklearn", "torch", "transformers"]
        },
        "blockers": [
            "authorized full dataset and split manifest",
            "trained checkpoints",
            "GPU dependency compatibility and explicit training request",
            "upstream license review",
        ],
        "training_executed": False,
        "weights_downloaded": False,
    }
