"""Explicit offline CLIs. Network acquisition is separate and opt-in; no model inference API."""

import argparse
import asyncio
import json
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel
from scammind_contracts import Conversation, ConversationMessage
from scammind_llm_providers import FakeLLMProvider

from .assets import DownloadSpec, download_public_asset
from .configuration import ResearchConfiguration, load_configuration
from .datasets import dataset_integrity, load_related_samples, load_split
from .evaluation import ProviderJudge, aggregate_scores, classification_report
from .inference import CrimeScriptInference, defensive_export
from .normalization import parse_output
from .schemas import (
    AnnotatedUtterance,
    CognitiveExperiment,
    CognitiveProtocol,
    DefensiveAssessment,
    GroundTruth,
    HumanRating,
    InstructionSample,
    JudgeInput,
    JudgeScore,
    LawOrderSample,
    NativeSample,
    Participant,
    Prediction,
    ResearchReport,
    StageMeasurement,
    TaskInput,
)
from .training import TrainingConfiguration, training_dry_run

PACKAGE_PATH = Path("research/papers/scriptmind")


async def _mock(
    inference: CrimeScriptInference, judge: ProviderJudge, samples: tuple[InstructionSample, ...]
) -> ResearchReport:
    outcomes = {}
    scores: list[JudgeScore] = []
    assessment: DefensiveAssessment | None = None
    for sample in samples:
        task = TaskInput(
            conversation=Conversation(
                conversation_id=sample.sample_id,
                messages=(
                    ConversationMessage(
                        message_id="fixture-context", role="user", content=sample.conversation
                    ),
                ),
            )
        )
        outcome = await inference.infer(task)
        outcomes[sample.sample_id] = outcome
        if outcome.prediction is not None:
            if assessment is None:
                assessment = defensive_export(task, outcome.prediction)
            for field in ("next_utterance", "rationale"):
                reference = getattr(sample.ground_truth, field)
                candidate = getattr(outcome.prediction, field)
                if reference and candidate:
                    scores.append(
                        await judge.score(
                            JudgeInput(
                                sample_id=sample.sample_id,
                                field=field,
                                reference=reference,
                                candidate=candidate,
                            )
                        )
                    )
    return ResearchReport.model_validate(
        {
            "result_origin": "MOCK_RESULT",
            "classification": classification_report(samples, outcomes, result_origin="MOCK_RESULT"),
            "judge_summary": aggregate_scores(scores),
            "defensive_assessment": assessment,
            "interpretation": "structural_verification_not_research_performance",
        }
    )


def mock_demo(config_path: Path) -> ResearchReport:
    config = load_configuration(config_path)
    base = config_path.resolve().parent
    samples = load_split(base / config.fixture, split="fixture", origin="synthetic_fixture")
    responses = [
        json.dumps(sample.ground_truth.model_dump(mode="json", exclude_none=True))
        for sample in samples
    ]
    inference = CrimeScriptInference(
        FakeLLMProvider(responses), config.model, base / config.csit_prompt
    )
    judge = ProviderJudge(
        FakeLLMProvider(str(s) for s in config.judge_scores),
        config.model,
        (base / config.judge_prompt).read_text(encoding="utf-8"),
        origin="MOCK_RESULT",
    )
    return asyncio.run(_mock(inference, judge, samples))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("mock-demo")
    demo.add_argument("--config", type=Path, default=PACKAGE_PATH / "configs/research.yaml")
    train = sub.add_parser("training-dry-run")
    train.add_argument("--config", type=Path, default=PACKAGE_PATH / "configs/training.yaml")
    inspect = sub.add_parser("inspect-dataset")
    inspect.add_argument("--directory", type=Path, required=True)
    related = sub.add_parser("inspect-related")
    related.add_argument("--directory", type=Path, default=Path("data/raw/scriptmind/laworder"))
    evaluate = sub.add_parser("evaluate-saved")
    evaluate.add_argument("--truth", type=Path, required=True)
    evaluate.add_argument("--predictions", type=Path, required=True)
    acquire = sub.add_parser("download-assets")
    acquire.add_argument("--root", type=Path, default=Path.cwd())
    acquire.add_argument("--plan", type=Path, default=PACKAGE_PATH / "configs/dataset.yaml")
    export = sub.add_parser("export-schemas")
    export.add_argument("--output", type=Path, default=PACKAGE_PATH / "schemas")
    args = parser.parse_args()
    try:
        if args.command == "mock-demo":
            print(mock_demo(args.config).model_dump_json(indent=2))
            return
        if args.command == "training-dry-run":
            result = training_dry_run(args.config)
        elif args.command == "inspect-related":
            related_results = {}
            for path in sorted(args.directory.glob("*.json")):
                related_samples = load_related_samples(path)
                related_results[path.name] = {
                    "records": len(related_samples),
                    "with_case_id": sum(s.case is not None for s in related_samples.values()),
                    "kind": "related_public_samples_not_CSID_splits",
                }
            result = {"assets": related_results, "raw_conversations_logged": False}
        elif args.command == "inspect-dataset":
            splits: tuple[Literal["train", "dev", "test"], ...] = ("train", "dev", "test")
            paths = {s: args.directory / f"task_SA_{s}.json" for s in splits}
            missing = [s for s, p in paths.items() if not p.is_file()]
            result = {
                "missing_splits": missing,
                "integrity": dataset_integrity(
                    {s: load_split(p, split=s) for s, p in paths.items() if p.is_file()}
                ),
            }
        elif args.command == "evaluate-saved":
            samples = load_split(args.truth, split="test")
            raw = json.loads(args.predictions.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("stored predictions require a sample-ID mapping")
            predictions = {
                k: parse_output(v if isinstance(v, str) else json.dumps(v)) for k, v in raw.items()
            }
            result = classification_report(
                samples, predictions, result_origin="saved_prediction_evaluation"
            )
        elif args.command == "download-assets":
            plan = yaml.safe_load(args.plan.read_text(encoding="utf-8"))
            records = []
            for item in plan["downloads"]:
                spec = DownloadSpec.model_validate(item)
                try:
                    records.append(download_public_asset(spec, args.root))
                except Exception as error:
                    records.append(
                        {
                            "asset_id": spec.asset_id,
                            "status": "unavailable",
                            "error_type": type(error).__name__,
                        }
                    )
            result = {"assets": records, "no_model_calls": True}
        elif args.command == "export-schemas":
            args.output.mkdir(parents=True, exist_ok=True)
            models: list[type[BaseModel]] = [
                CognitiveProtocol,
                AnnotatedUtterance,
                HumanRating,
                ResearchConfiguration,
                NativeSample,
                LawOrderSample,
                GroundTruth,
                InstructionSample,
                TaskInput,
                Prediction,
                JudgeInput,
                JudgeScore,
                Participant,
                StageMeasurement,
                CognitiveExperiment,
                DefensiveAssessment,
                ResearchReport,
                TrainingConfiguration,
            ]
            for model in models:
                (args.output / f"{model.__name__}.schema.json").write_text(
                    json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
            result = {"schemas_exported": len(models)}
        else:
            raise ValueError("unknown command")
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except Exception as error:
        # No raw dataset excerpts, credentials or validation inputs in CLI logs.
        print(json.dumps({"status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
