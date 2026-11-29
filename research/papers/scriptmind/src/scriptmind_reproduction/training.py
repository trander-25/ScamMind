"""Training plan/dry-run only. No hidden model download, trainer execution or checkpoint writes."""

from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field

from .schemas import ResearchModel, Text


class TrainingConfiguration(ResearchModel):
    provenance: Literal["ORIGINAL_PAPER"]
    method: Literal["QLoRA"]
    optimizer: Literal["paged_adamw"]
    learning_rate: float = Field(gt=0, allow_inf_nan=False)
    epochs: int = Field(gt=0, strict=True)
    reported_hardware: Text
    reported_hours: float = Field(gt=0)
    target_layer_families: tuple[Text, ...]
    model_id: Text | None
    lora_rank: int | None = Field(default=None, gt=0)
    lora_alpha: int | None = Field(default=None, gt=0)
    lora_dropout: float | None = Field(default=None, ge=0, lt=1)
    batch_size: int | None = Field(default=None, gt=0)
    gradient_accumulation_steps: int | None = Field(default=None, gt=0)
    max_sequence_length: int | None = Field(default=None, gt=0)
    random_seed: int | None = None
    exact_target_modules: tuple[Text, ...] | None = None


def training_dry_run(path: Path) -> dict[str, object]:
    config = TrainingConfiguration.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    required = (
        "model_id",
        "lora_rank",
        "lora_alpha",
        "lora_dropout",
        "batch_size",
        "gradient_accumulation_steps",
        "max_sequence_length",
        "random_seed",
        "exact_target_modules",
    )
    missing = [key for key in required if getattr(config, key) is None]
    return {
        "operation": "configuration_validation_only",
        "configuration": config.model_dump(mode="json"),
        "missing_parameters": missing,
        "status": "BLOCKED" if missing else "PLAN_VALIDATED_NOT_EXECUTED",
        "additional_prerequisites": [
            "authorized dataset splits and model access",
            "optional training dependencies, rights and compatibility review",
        ],
        "training_executed": False,
        "weights_downloaded": False,
    }
