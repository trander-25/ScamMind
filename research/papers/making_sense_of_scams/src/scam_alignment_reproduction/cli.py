"""Explicit local commands; only acquire_lovefraud.py uses network."""

import argparse
import hashlib
import io
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from .backends import LocalSentenceEncoder, LocalSpacyParser, RegexTokenizer, SuppliedFeatures
from .evaluation import evaluate_study
from .experiments import export_experiment_1, run_experiment_1, run_record
from .hints import make_hint
from .interfaces import DependencyParser, EmbeddingProvider
from .pipeline import analyze
from .preprocessing import build_rounds
from .schemas import (
    AlignmentPattern,
    AlignmentScore,
    AlignmentTrajectory,
    AnalysisConfig,
    AnalysisResult,
    Conversation,
    DatasetMetadata,
    DialogueRound,
    DiscourseState,
    ExperimentResult,
    FinancialRequestAnnotation,
    Message,
    SensemakingHint,
    StudyTrial,
)

PACKAGE = Path(__file__).resolve().parents[2]
REPOSITORY = PACKAGE.parents[2]


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_config(path: Path) -> AnalysisConfig:
    return AnalysisConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def demo() -> dict[str, Any]:
    fixture = load_json(PACKAGE / "examples/synthetic.json")
    conversation = Conversation.model_validate(fixture["conversation"])
    backend = SuppliedFeatures(fixture["features"])
    config = load_config(PACKAGE / "configs/offline.yaml")
    result = analyze(conversation, config, RegexTokenizer(), backend, backend)
    rounds = build_rounds(conversation)
    return {
        "result_kind": "synthetic_verification",
        "analysis": result.model_dump(mode="json"),
        "hint": make_hint(result, rounds, 4).model_dump(mode="json"),
        "scientific_reproduction": False,
    }


def export_schemas(destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    for model in (
        Message,
        Conversation,
        DialogueRound,
        AlignmentScore,
        AlignmentTrajectory,
        DiscourseState,
        AlignmentPattern,
        SensemakingHint,
        AnalysisResult,
        DatasetMetadata,
        ExperimentResult,
        FinancialRequestAnnotation,
        AnalysisConfig,
        StudyTrial,
    ):
        (destination / f"{model.__name__}.schema.json").write_text(
            json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def experiment_1(args: argparse.Namespace) -> None:
    from .ingestion import read_lovefraud

    config = load_config(args.config)
    parser: DependencyParser
    encoder: EmbeddingProvider
    hashes = {"input_manifest": hashlib.sha256(args.inputs.read_bytes()).hexdigest()}
    if args.features:
        feature_data = load_json(args.features)
        if (feature_data["parser_id"], feature_data["encoder_id"]) != (
            config.parser_id,
            config.encoder_id,
        ):
            raise ValueError("feature metadata IDs differ from runtime configuration")
        parser = encoder = SuppliedFeatures(feature_data["features"])
        hashes["supplied_features"] = hashlib.sha256(args.features.read_bytes()).hexdigest()
    else:
        if not args.parser_path or not args.encoder_path:
            raise ValueError("supply features OR both existing local parser/encoder paths")
        parser = LocalSpacyParser(args.parser_path)
        encoder = LocalSentenceEncoder(args.encoder_path)
    inputs = []
    for entry in load_json(args.inputs):
        conversation = read_lovefraud(
            Path(entry["path"]),
            entry["conversation_id"],
            entry["speaker_map"],
            encoding=entry.get("encoding", "utf-8-sig"),
        )
        annotation = FinancialRequestAnnotation.model_validate(entry["annotation"])
        inputs.append((conversation, annotation))
        hashes[conversation.conversation_id] = conversation.source_sha256 or "unavailable"
    _, metrics = run_experiment_1(inputs, config, RegexTokenizer(), parser, encoder)
    report = run_record(
        args.run_id,
        "experiment_1",
        args.result_kind,
        config.model_dump(mode="json"),
        hashes,
        metrics,
        REPOSITORY,
    )
    export_experiment_1(report, args.output, plots=args.plots)
    print(
        json.dumps(
            {
                "run_id": report.run_id,
                "result_kind": report.result_kind,
                "retained_conversations": metrics["retained_conversations"],
            }
        )
    )


def main() -> None:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo")
    schema = commands.add_parser("schemas")
    schema.add_argument("--output", type=Path, default=PACKAGE / "schemas")
    annotation = commands.add_parser("annotation-template")
    annotation.add_argument("--conversation", type=Path, required=True)
    annotation.add_argument("--output", type=Path, required=True)
    ingest = commands.add_parser("ingest")
    ingest.add_argument("--path", type=Path, required=True)
    ingest.add_argument("--conversation-id", required=True)
    ingest.add_argument("--speaker-map", type=Path, required=True)
    ingest.add_argument("--encoding", default="utf-8-sig")
    ingest.add_argument("--output", type=Path, required=True)
    exp1 = commands.add_parser("experiment-1")
    exp1.add_argument("--inputs", type=Path, required=True)
    exp1.add_argument("--config", type=Path, required=True)
    backend = exp1.add_mutually_exclusive_group()
    backend.add_argument("--features", type=Path)
    backend.add_argument("--parser-path", type=Path)
    exp1.add_argument("--encoder-path", type=Path)
    exp1.add_argument("--output", type=Path, required=True)
    exp1.add_argument("--run-id", required=True)
    exp1.add_argument(
        "--result-kind", choices=["experimental", "synthetic_verification"], default="experimental"
    )
    exp1.add_argument("--plots", action="store_true")
    study = commands.add_parser("study-evaluate")
    study.add_argument("--records", type=Path, required=True)
    study.add_argument("--output", type=Path, required=True)
    study.add_argument("--run-id", required=True)
    args = parser.parse_args()
    if args.command == "demo":
        print(json.dumps(demo(), ensure_ascii=False, indent=2))
    elif args.command == "schemas":
        export_schemas(args.output)
    elif args.command == "annotation-template":
        conversation = Conversation.model_validate(load_json(args.conversation))
        if not conversation.source_sha256:
            raise ValueError("native source checksum required")
        template = FinancialRequestAnnotation(
            conversation_id=conversation.conversation_id,
            source_sha256=conversation.source_sha256,
            annotator_id="replace-with-pseudonymous-reviewer",
            status="uncertain",
        )
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(template.model_dump_json(indent=2) + "\n")
    elif args.command == "ingest":
        from .ingestion import read_lovefraud

        conversation = read_lovefraud(
            args.path, args.conversation_id, load_json(args.speaker_map), encoding=args.encoding
        )
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(conversation.model_dump_json(indent=2) + "\n")
        print(
            json.dumps(
                {
                    "conversation_id": conversation.conversation_id,
                    "messages": len(conversation.messages),
                    "text_logged": False,
                }
            )
        )
    elif args.command == "experiment-1":
        experiment_1(args)
    else:
        records = [StudyTrial.model_validate(row) for row in load_json(args.records)]
        metrics = evaluate_study(records)
        report = run_record(
            args.run_id,
            "experiment_2",
            "experimental",
            {"confidence_aggregation": "observed_trial_then_participant_means"},
            {"records": hashlib.sha256(args.records.read_bytes()).hexdigest()},
            metrics,
            REPOSITORY,
        )
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(report.model_dump_json(indent=2) + "\n")
        print(json.dumps({"run_id": report.run_id, "decision_maker": "human"}))


if __name__ == "__main__":
    main()
