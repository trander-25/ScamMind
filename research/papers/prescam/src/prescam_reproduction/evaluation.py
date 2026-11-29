"""Offline metrics and saved-action judging; paper results are never runtime constants."""

from collections import defaultdict
from collections.abc import Sequence
from importlib import import_module
from statistics import mean
from typing import Self

from pydantic import Field, StrictBool, model_validator

from .llm import JsonProvider
from .schemas import PsychologicalTechnique, ResearchModel, ScoredPrefix, Text


def evaluate_termination(
    predictions: Sequence[ScoredPrefix], *, target_fpr: float
) -> dict[str, object]:
    if not 0 <= target_fpr <= 1 or not predictions:
        raise ValueError("nonempty predictions and FPR target in [0,1] required")
    keys = [(p.example.scam_id, p.example.round_index) for p in predictions]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate case/turn prediction")
    by_case: dict[str, list[ScoredPrefix]] = defaultdict(list)
    for p in predictions:
        by_case[p.example.scam_id].append(p)
    if any(len({p.example.total_rounds for p in rows}) != 1 for rows in by_case.values()):
        raise ValueError("conflicting evaluation horizons")
    valid = [p for p in predictions if p.score is not None]
    labels = [p.example.label_binary for p in valid]
    scores = [p.score for p in valid]
    base: dict[str, object] = {
        "n_labeled": len(predictions),
        "n_valid": len(valid),
        "invalid_count": len(predictions) - len(valid),
        "n_cases": len(by_case),
        "metric_profile": "source_resolved_ROC_AUC_average_precision_test_calibrated_AT",
        "calibration_split": "test; paper reproduction only, not deployment calibration",
        "auc": None,
        "aupr": None,
        "threshold": None,
        "achieved_fpr": None,
        "at_mean_fired_only": None,
        "n_fired": 0,
        "firing_rate_all_cases": 0.0,
        "target_fpr": target_fpr,
    }
    if len(set(labels)) < 2:
        return base
    metrics = import_module("sklearn.metrics")
    fpr, _, thresholds = metrics.roc_curve(labels, scores)
    selected = max(i for i, rate in enumerate(fpr) if rate <= target_fpr)
    threshold = float(thresholds[selected])
    at: list[int] = []
    for rows in by_case.values():
        firing = [p for p in rows if p.score is not None and p.score >= threshold]
        if firing:
            first = min(firing, key=lambda p: p.example.round_index)
            at.append(first.example.total_rounds - first.example.round_index)
    from math import isfinite

    base.update(
        {
            "auc": float(metrics.roc_auc_score(labels, scores)),
            "aupr": float(metrics.average_precision_score(labels, scores)),
            "threshold": threshold if isfinite(threshold) else None,
            "threshold_above_all_scores": not isfinite(threshold),
            "achieved_fpr": float(fpr[selected]),
            "at_mean_fired_only": mean(at) if at else None,
            "n_fired": len(at),
            "firing_rate_all_cases": len(at) / len(by_case),
        }
    )
    return base


class StoredActionCase(ResearchModel):
    case_id: Text
    ground_truth_actions: tuple[Text, ...] = Field(repr=False)
    predicted_actions: tuple[Text, ...] = Field(repr=False)
    gold_pts: tuple[PsychologicalTechnique, ...]


class JudgeVerdict(ResearchModel):
    action_hits: tuple[StrictBool, ...]
    precision_hits: tuple[StrictBool, ...]
    pts_found: tuple[PsychologicalTechnique, ...]

    @model_validator(mode="after")
    def reject_duplicate_pts(self) -> Self:
        if len(set(self.pts_found)) != len(self.pts_found):
            raise ValueError("duplicate judge PT label")
        return self


def score_action_case(case: StoredActionCase, verdict: JudgeVerdict) -> dict[str, object]:
    if len(verdict.action_hits) != len(case.ground_truth_actions):
        raise ValueError("action hit vector length must match gold actions")
    if len(verdict.precision_hits) != len(case.predicted_actions):
        raise ValueError("precision hit vector length must match predicted actions")
    gold = set(case.gold_pts)
    return {
        "case_id": case.case_id,
        "action_hit_rate": mean(verdict.action_hits) if verdict.action_hits else None,
        "precision": mean(verdict.precision_hits) if verdict.precision_hits else None,
        "pt_hit_rate": len(gold & set(verdict.pts_found)) / len(gold) if gold else None,
        "temporal_order_evaluated": False,
    }


def macro_action_metrics(
    cases: Sequence[StoredActionCase], verdicts: Sequence[JudgeVerdict]
) -> dict[str, object]:
    if len(cases) != len(verdicts) or len({c.case_id for c in cases}) != len(cases):
        raise ValueError("unique aligned cases and verdicts required")
    rows = [score_action_case(c, v) for c, v in zip(cases, verdicts, strict=True)]
    result: dict[str, object] = {
        "n_cases": len(rows),
        "aggregation": "macro_by_case; undefined denominators omitted with coverage",
    }
    for field in ("action_hit_rate", "pt_hit_rate", "precision"):
        values = [float(value) for row in rows if isinstance(value := row[field], (float, int))]
        result[field] = mean(values) if values else None
        result[f"{field}_n_defined"] = len(values)
    return result


class ProviderActionJudge:
    """Judges supplied annotations/predictions, never requests new scam continuations."""

    def __init__(self, adapter: JsonProvider) -> None:
        self.adapter = adapter

    async def judge(self, case: StoredActionCase) -> JudgeVerdict:
        if self.adapter.model.provider_id != "fake":
            raise ValueError("live action judging is not enabled by this offline workflow")
        result = await self.adapter.structured("judge", case.model_dump(), JudgeVerdict)
        score_action_case(case, result)
        return result


def judge_agreement(original: Sequence[int], reviewer: Sequence[int]) -> dict[str, object]:
    if (
        not original
        or len(original) != len(reviewer)
        or any(v not in {0, 1} for v in [*original, *reviewer])
    ):
        raise ValueError("paired binary judgments required")
    metrics = import_module("sklearn.metrics")
    # Orientation: original is reference, reviewer is prediction (Table 8 counts).
    from math import isfinite

    kappa = float(metrics.cohen_kappa_score(original, reviewer))
    return {
        "agreement": float(metrics.accuracy_score(original, reviewer)),
        "cohen_kappa": kappa if isfinite(kappa) else None,
        "precision": float(metrics.precision_score(original, reviewer, zero_division=0)),
        "recall": float(metrics.recall_score(original, reviewer, zero_division=0)),
        "f1": float(metrics.f1_score(original, reviewer, zero_division=0)),
        "reference": "original",
        "prediction": "reviewer",
    }


class HumanQualityRating(ResearchModel):
    case_id: Text
    reviewer_id: Text
    condition: str
    PT_Accuracy: int = Field(ge=0, le=2, strict=True)
    Summary_Quality: int = Field(ge=0, le=2, strict=True)
    Round_Structure: int = Field(ge=0, le=2, strict=True)
    Verbatim_Accuracy: int = Field(ge=0, le=2, strict=True)


def temporal_consistency(matched_reference_indices: Sequence[int]) -> float | None:
    """EXTENSION: fraction of adjacent matched indices that strictly increase."""
    if any(i < 0 for i in matched_reference_indices):
        raise ValueError("matched indices must be nonnegative")
    pairs = list(zip(matched_reference_indices, matched_reference_indices[1:], strict=False))
    return sum(a < b for a, b in pairs) / len(pairs) if pairs else None


def abstention_report(truth: Sequence[bool], decisions: Sequence[bool | None]) -> dict[str, object]:
    if not truth or len(truth) != len(decisions):
        raise ValueError("aligned nonempty decisions required")
    decided = [(a, b) for a, b in zip(truth, decisions, strict=True) if b is not None]
    return {
        "metric_provenance": "EXTENSION",
        "coverage": len(decided) / len(truth),
        "abstention_rate": 1 - len(decided) / len(truth),
        "accuracy_when_decided": sum(a == b for a, b in decided) / len(decided)
        if decided
        else None,
    }


def rouge_l_from_saved_text(reference: str, candidate: str) -> float:
    """Optional original-code profile: rouge-score with Porter stemming, no LLM generation."""
    scorer = import_module("rouge_score.rouge_scorer").RougeScorer(["rougeL"], use_stemmer=True)
    return float(scorer.score(reference, candidate)["rougeL"].fmeasure)


class SavedBERTScore(ResearchModel):
    case_id: Text
    f1: float = Field(allow_inf_nan=False)
    model_identifier: Text
    run_reference: Text
