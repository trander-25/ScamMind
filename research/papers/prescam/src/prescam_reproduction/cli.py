"""Offline composition root; public asset download is a separate explicit subcommand."""

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel
from scammind_contracts import Conversation, ConversationMessage
from scammind_llm_providers import FakeLLMProvider

from . import schemas
from .adapters import shared_context
from .boundary import select_boundary
from .configuration import RuntimeConfiguration, load_runtime
from .evaluation import (
    HumanQualityRating,
    JudgeVerdict,
    ProviderActionJudge,
    SavedBERTScore,
    StoredActionCase,
    score_action_case,
)
from .forecasting import defensive_forecast
from .ingestion import DatasetManifest, SMSObservation, export_chains, load_native, read_records
from .llm import JsonProvider, ProviderTerminationScorer
from .pipeline import StructuralizationPipeline
from .resources import ResourceDownload, acquire_resource
from .schemas import PaperStructure, ScamKillChain, ScamReport
from .training import ModelPlan, TrainingPlan, training_dry_run

PACKAGE = Path("research/papers/prescam")


def _setup_demo(
    config_path: Path,
) -> tuple[RuntimeConfiguration, dict[str, Any], ScamReport, JsonProvider, FakeLLMProvider]:
    config = load_runtime(config_path)
    base = config_path.resolve().parent
    fixture = json.loads((base / config.fixture).read_text(encoding="utf-8"))
    report = ScamReport.model_validate(fixture["report"])
    structural = PaperStructure.model_validate(fixture["structure"])
    responses = [
        "RESULT: YES",
        structural.model_dump_json(),
        structural.model_dump_json(),
        json.dumps({"risk_score": fixture["termination_score"]}),
        json.dumps(fixture["judge_verdict"]),
    ]
    provider = FakeLLMProvider(responses)
    adapter = JsonProvider(provider, config.provider, base / config.prompts)
    return config, fixture, report, adapter, provider


async def _demo(
    config: RuntimeConfiguration,
    fixture: dict[str, Any],
    report: ScamReport,
    adapter: JsonProvider,
    provider: FakeLLMProvider,
) -> tuple[dict[str, object], ScamKillChain]:
    result = await StructuralizationPipeline(adapter, reflection=config.reflection).process(report)
    if result.chain is None:
        raise ValueError("neutral fixture pipeline did not produce a valid chain")
    # Prefix is only the first observed marker; no original full report/outcome leaks to Task 1.
    prefix = shared_context(
        Conversation(
            conversation_id=report.report_id,
            messages=(
                ConversationMessage(
                    message_id="report", role="user", content=fixture["observed_prefix"]
                ),
            ),
        ),
        observed_round_index=1,
    )
    proximity = await ProviderTerminationScorer(adapter).predict(prefix)
    boundary = select_boundary(
        [(int(t), float(s)) for t, s in fixture["boundary_scores"]],
        threshold=config.boundary_threshold,
    )
    forecast = defensive_forecast(result.chain.engagement[:1], context_present=True)
    case = StoredActionCase.model_validate(fixture["judge_case"])
    verdict = await ProviderActionJudge(adapter).judge(case)
    return {
        "result_origin": "MOCK_RESULT",
        "interpretation": "structural_verification_not_research_performance",
        "pipeline_status": result.status,
        "rounds_validated": len(result.chain.engagement),
        "reflection_audit": result.audit.model_dump(mode="json") if result.audit else None,
        "termination": proximity.model_dump(mode="json"),
        "boundary": boundary.model_dump(mode="json"),
        "defensive_forecast": forecast.model_dump(mode="json"),
        "scripted_judge_metrics": score_action_case(case, verdict),
        "shared_fake_requests": len(provider.requests),
    }, result.chain


def mock_demo(config_path: Path, export_path: Path | None = None) -> dict[str, object]:
    result, chain = asyncio.run(_demo(*_setup_demo(config_path)))
    if export_path is not None:
        export_chains(export_path, [chain])
        result["exported_chain_count"] = 1
    return result


def export_schemas(destination: Path) -> int:
    models = [
        value
        for value in vars(schemas).values()
        if isinstance(value, type)
        and issubclass(value, BaseModel)
        and value.__module__ == schemas.__name__
        and value is not schemas.ResearchModel
    ]
    models.extend(
        [
            DatasetManifest,
            SMSObservation,
            RuntimeConfiguration,
            ResourceDownload,
            ModelPlan,
            TrainingPlan,
            StoredActionCase,
            JudgeVerdict,
            HumanQualityRating,
            SavedBERTScore,
        ]
    )
    destination.mkdir(parents=True, exist_ok=True)
    for model in models:
        (destination / f"{model.__name__}.schema.json").write_text(
            json.dumps(model.model_json_schema(), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return len(models)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    demo = sub.add_parser("mock-demo")
    demo.add_argument("--config", type=Path, default=PACKAGE / "configs/default.yaml")
    demo.add_argument("--export", type=Path)
    train = sub.add_parser("training-dry-run")
    train.add_argument("--config", type=Path, default=PACKAGE / "configs/models.yaml")
    inspect = sub.add_parser("inspect-native")
    inspect.add_argument("--path", type=Path, default=Path("data/raw/prescam/prescam/demo.json"))
    local = sub.add_parser("inspect-local")
    local.add_argument("--path", type=Path, required=True)
    schema = sub.add_parser("export-schemas")
    schema.add_argument("--output", type=Path, default=PACKAGE / "schemas")
    download = sub.add_parser("download-resource")
    download.add_argument("--resource-id", required=True)
    download.add_argument("--plan", type=Path, default=PACKAGE / "configs/downloads.yaml")
    args = parser.parse_args()
    try:
        if args.command == "mock-demo":
            result = mock_demo(args.config, args.export)
        elif args.command == "training-dry-run":
            result = training_dry_run(args.config)
        elif args.command == "inspect-native":
            rows = load_native(args.path)
            result = {
                "record_count": len(rows),
                "unique_source_ids": len({r.scam_id for r in rows}),
                "schema_status": "validated",
                "raw_content_logged": False,
            }
        elif args.command == "inspect-local":
            rows_raw = list(read_records(args.path))
            result = {
                "record_count": len(rows_raw),
                "columns": sorted(set().union(*(r.keys() for r in rows_raw))),
                "privacy_status": "unreviewed",
                "raw_content_logged": False,
            }
        elif args.command == "download-resource":
            plan = yaml.safe_load(args.plan.read_text(encoding="utf-8"))
            item = next(r for r in plan["downloads"] if r["resource_id"] == args.resource_id)
            result = acquire_resource(ResourceDownload.model_validate(item), Path.cwd())
        else:
            result = {"schemas_exported": export_schemas(args.output)}
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except Exception as error:
        print(json.dumps({"status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
