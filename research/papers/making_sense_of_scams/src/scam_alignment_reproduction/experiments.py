"""Executable experiment infrastructure, not original results or an executed user study."""

import csv
import hashlib
import importlib
import json
import platform
import random
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from .evaluation import mean_ci, signed_rank
from .interfaces import DependencyParser, EmbeddingProvider, Tokenizer
from .pipeline import analyze
from .preprocessing import before_request
from .schemas import (
    LEVELS,
    AnalysisConfig,
    AnalysisResult,
    Conversation,
    ExperimentResult,
    FinancialRequestAnnotation,
)
from .temporal import correlation, ranks

SOURCE_HASH = "896f7f68b9db154853060e803ed1a24b5df3925362af9135f70cc75d7ffb19bf"


def run_experiment_1(
    inputs: Sequence[tuple[Conversation, FinancialRequestAnnotation]],
    config: AnalysisConfig,
    tokenizer: Tokenizer,
    parser: DependencyParser,
    encoder: EmbeddingProvider,
) -> tuple[list[AnalysisResult], dict[str, Any]]:
    results = []
    excluded = []
    seen = set()
    for conversation, annotation in inputs:
        if conversation.conversation_id in seen:
            raise ValueError("duplicate conversation in experiment cohort")
        seen.add(conversation.conversation_id)
        if annotation.conversation_id != conversation.conversation_id:
            raise ValueError("annotation conversation mismatch")
        if annotation.source_sha256 != conversation.source_sha256:
            raise ValueError("annotation source checksum mismatch")
        if annotation.status != "verified_financial_request":
            excluded.append(
                {"conversation_id": conversation.conversation_id, "reason": annotation.status}
            )
            continue
        try:
            rounds = before_request(
                conversation, annotation, edge_policy=config.boundary_round_policy
            )
        except ValueError as exc:
            if str(exc) != "insufficient pre-request rounds":
                raise
            excluded.append({"conversation_id": conversation.conversation_id, "reason": str(exc)})
            continue
        results.append(analyze(conversation, config, tokenizer, parser, encoder, rounds=rounds))
    if not results:
        raise ValueError("no eligible manually annotated 40-round conversations")
    metrics = aggregate_trajectories(results)
    metrics.update(
        exclusions=excluded,
        retained_conversations=len(results),
        paper_reported_retained=47,
        matches_original_cohort="unverified",
        incomplete_boundary_round_policy=config.boundary_round_policy,
        selected_source_ids={r.conversation_id: r.evidence_ids for r in results},
    )
    return results, metrics


def aggregate_trajectories(results: Sequence[AnalysisResult]) -> dict[str, Any]:
    if not results or any(r.analyzed_rounds != 40 for r in results):
        raise ValueError("Exp1 requires nonempty cohort with exactly40rounds each")
    metrics: dict[str, Any] = {}
    for index, level in enumerate(LEVELS):
        curves = [r.trajectories[index] for r in results]
        round_statistics = []
        for t in range(40):
            values = [value for c in curves if (value := c.scores[t].value) is not None]
            round_statistics.append({"round_index": t + 1, **mean_ci(values)})
        rho_by_case: dict[str, float | None] = {}
        for result, curve in zip(results, curves, strict=True):
            valid = [(float(s.round_index), s.value) for s in curve.scores if s.value is not None]
            rho_by_case[result.conversation_id] = correlation(
                ranks([v[0] for v in valid]), ranks([v[1] for v in valid])
            )
        rhos = [r for r in rho_by_case.values() if r is not None]
        metrics[level] = {
            "round_statistics": round_statistics,
            "rho_by_conversation": rho_by_case,
            "wilcoxon_median_rho_zero": signed_rank(rhos),
            "undefined_rho_cases": len(curves) - len(rhos),
        }
    return metrics


def run_record(
    run_id: str,
    experiment: Literal["experiment_1", "experiment_2", "ablation"],
    result_kind: Literal["synthetic_verification", "experimental"],
    config: dict[str, Any],
    dataset_hashes: dict[str, str],
    metrics: dict[str, Any],
    repository: Path,
) -> ExperimentResult:
    def git(*args: str) -> str | None:
        process = subprocess.run(["git", *args], cwd=repository, capture_output=True, text=True)
        return process.stdout.strip() if process.returncode == 0 else None

    canonical = json.dumps(config, sort_keys=True, ensure_ascii=False).encode("utf-8")
    lock = repository / "uv.lock"
    return ExperimentResult(
        run_id=run_id,
        experiment=experiment,
        result_kind=result_kind,
        executed_at=datetime.now(UTC).isoformat(),
        source_id="arxiv:2604.23973v1",
        source_sha256=SOURCE_HASH,
        dataset_hashes=dataset_hashes,
        configuration=config,
        config_sha256=hashlib.sha256(canonical).hexdigest(),
        model_identifiers={
            key: str(config[key])
            for key in ("parser_id", "encoder_id", "tokenizer_id")
            if key in config
        },
        environment={
            "python": sys.version,
            "platform": platform.platform(),
            "uv_lock_sha256": hashlib.sha256(lock.read_bytes()).hexdigest()
            if lock.exists()
            else None,
            "git_commit": git("rev-parse", "HEAD"),
            "git_dirty": bool(git("status", "--porcelain")),
        },
        metrics=metrics,
        limitations=(
            "Original backend/hint/study settings unavailable.",
            "Execution is not successful scientific reproduction.",
        ),
    )


def export_experiment_1(report: ExperimentResult, output: Path, *, plots: bool = False) -> None:
    if report.experiment != "experiment_1":
        raise ValueError("expected experiment1 report")
    output.mkdir(parents=True, exist_ok=False)
    (output / "report.json").write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    with (output / "trajectories.csv").open("w", encoding="utf-8", newline="") as handle:
        fields = ["level", "round_index", "n", "mean", "lower", "upper", "estimator"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for level in LEVELS:
            for row in report.metrics[level]["round_statistics"]:
                writer.writerow({"level": level, **row})
    if plots:
        mpl = importlib.import_module("matplotlib")
        mpl.use("Agg")
        plt = importlib.import_module("matplotlib.pyplot")
        fig, ax = plt.subplots(figsize=(8, 4))
        for level in LEVELS:
            rows = report.metrics[level]["round_statistics"]
            x = [r["round_index"] for r in rows]
            ax.plot(
                x, [r["mean"] if r["mean"] is not None else float("nan") for r in rows], label=level
            )
            lo = [r["lower"] if r["lower"] is not None else float("nan") for r in rows]
            hi = [r["upper"] if r["upper"] is not None else float("nan") for r in rows]
            ax.fill_between(x, lo, hi, alpha=0.12)
        ax.set(xlabel="Round", ylabel="Alignment", title=f"{report.result_kind}: {report.run_id}")
        ax.legend()
        fig.tight_layout()
        fig.savefig(output / "trajectories.png", dpi=160)
        plt.close(fig)


def balanced_assignments(
    participant_ids: Sequence[str],
    dialogue_ids: Sequence[str],
    seed: int,
) -> dict[str, list[dict[str, Any]]]:
    """EXTENSION schedule, not the unpublished original counterbalance algorithm."""
    if len(dialogue_ids) != 20 or len(set(dialogue_ids)) != 20:
        raise ValueError("future protocol requires20unique dialogues")
    if len(set(participant_ids)) != len(participant_ids):
        raise ValueError("duplicate participant IDs")
    rng = random.Random(seed)
    result = {}
    for index, pid in enumerate(participant_ids):
        assignments = [
            {"dialogue_id": did, "condition": (j + index) % 5} for j, did in enumerate(dialogue_ids)
        ]
        rng.shuffle(assignments)
        result[pid] = assignments
    return result
