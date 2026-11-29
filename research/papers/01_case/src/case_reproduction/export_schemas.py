"""Generate reviewed snapshots; schemas.py remains the source of truth."""

import argparse
import json
from pathlib import Path

from pydantic import BaseModel

from .configuration import RuntimeConfiguration
from .evaluation import EvaluationReport, LabeledExample
from .schemas import CaseIntelligence, IntelligenceRecord, SafetyAssessment

MODELS: dict[str, type[BaseModel]] = {
    "case_intelligence": CaseIntelligence,
    "safety_assessment": SafetyAssessment,
    "intelligence_record": IntelligenceRecord,
    "runtime_configuration": RuntimeConfiguration,
    "evaluation_example": LabeledExample,
    "evaluation_report": EvaluationReport,
}


def export_schemas(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for name, model in MODELS.items():
        (output / f"{name}.schema.json").write_text(
            json.dumps(model.model_json_schema(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("research/papers/01_case/schemas"))
    export_schemas(parser.parse_args().output)
