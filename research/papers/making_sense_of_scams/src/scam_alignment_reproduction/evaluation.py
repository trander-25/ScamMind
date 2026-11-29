"""Human metrics and paired statistics; P1 IV p4-6, standard formulas/choices documented."""

import importlib
import itertools
import math
from collections import defaultdict
from collections.abc import Sequence
from statistics import mean, stdev
from typing import Any

from .schemas import StudyTrial


def classification_metrics(truth: Sequence[bool], predicted: Sequence[bool]) -> dict[str, Any]:
    if len(truth) != len(predicted) or not truth:
        raise ValueError("nonempty equal-length human labels required")
    if any(type(x) is not bool for x in (*truth, *predicted)):
        raise ValueError("labels must be booleans")
    tp = sum(t and p for t, p in zip(truth, predicted, strict=True))
    fp = sum(not t and p for t, p in zip(truth, predicted, strict=True))
    fn = sum(t and not p for t, p in zip(truth, predicted, strict=True))
    tn = len(truth) - tp - fp - fn
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
    }


def finite(values: Sequence[float]) -> None:
    if not all(math.isfinite(x) for x in values):
        raise ValueError("nonfinite statistical input")


def mean_ci(values: Sequence[float]) -> dict[str, Any]:
    finite(values)
    n = len(values)
    result: dict[str, Any] = {
        "n": n,
        "mean": mean(values) if n else None,
        "lower": None,
        "upper": None,
        "estimator": "Student-t 95%, implementation EXTENSION",
    }
    if n >= 2:
        stats = importlib.import_module("scipy.stats")
        half_width = float(stats.t.ppf(0.975, n - 1)) * stdev(values) / math.sqrt(n)
        result.update(lower=mean(values) - half_width, upper=mean(values) + half_width)
    return result


def signed_rank(differences: Sequence[float]) -> dict[str, Any]:
    finite(differences)
    n = len(differences)
    if n < 2:
        return {"n": n, "statistic": None, "p": None, "reason": "insufficient_pairs"}
    if not any(differences):
        return {"n": n, "statistic": 0.0, "p": 1.0, "reason": "all_differences_zero"}
    stats = importlib.import_module("scipy.stats")
    test = stats.wilcoxon(differences, alternative="two-sided", zero_method="wilcox", method="auto")
    return {
        "n": n,
        "statistic": float(test.statistic),
        "p": float(test.pvalue),
        "zero_method": "wilcox",
        "method": "auto",
        "alternative": "two-sided",
    }


def paired_tests(conditions: dict[str, dict[str, float]]) -> dict[str, Any]:
    """Require matching participant IDs; do not silently discard incomplete pairs."""
    if len(conditions) < 3:
        raise ValueError("Friedman requires >=3 paired conditions")
    labels = sorted(conditions)
    ids = sorted(conditions[labels[0]])
    if any(set(conditions[label]) != set(ids) for label in labels):
        raise ValueError("participant IDs must match across conditions")
    columns = [[conditions[label][pid] for pid in ids] for label in labels]
    for column in columns:
        finite(column)
    if len(ids) < 3:
        return {"n": len(ids), "friedman": None, "pairs": [], "reason": "insufficient_participants"}
    if all(len({conditions[label][pid] for label in labels}) == 1 for pid in ids):
        friedman: dict[str, Any] = {"statistic": 0.0, "p": 1.0, "reason": "all_conditions_tied"}
    else:
        test = importlib.import_module("scipy.stats").friedmanchisquare(*columns)
        friedman = {"statistic": float(test.statistic), "p": float(test.pvalue)}
    pairs = []
    for left, right in itertools.combinations(labels, 2):
        test = signed_rank([conditions[left][pid] - conditions[right][pid] for pid in ids])
        pairs.append({"left": left, "right": right, **test})
    ordered = sorted(range(len(pairs)), key=lambda i: pairs[i]["p"])
    previous = 0.0
    for rank, index in enumerate(ordered):
        previous = max(previous, min(1.0, pairs[index]["p"] * (len(pairs) - rank)))
        pairs[index]["p_holm_extension"] = previous
    return {"n": len(ids), "participant_ids": ids, "friedman": friedman, "pairs": pairs}


def evaluate_study(trials: Sequence[StudyTrial]) -> dict[str, Any]:
    if not trials:
        raise ValueError("no human study records")
    truths: dict[str, bool] = {}
    for trial in trials:
        if trial.dialogue_id in truths and truths[trial.dialogue_id] != trial.truth_scam:
            raise ValueError("inconsistent ground truth for a dialogue")
        truths[trial.dialogue_id] = trial.truth_scam
    keys = [(t.participant_id, t.dialogue_id) for t in trials]
    if len(keys) != len(set(keys)):
        raise ValueError("participant must see each dialogue at most once")
    groups: dict[tuple[str, int], list[StudyTrial]] = defaultdict(list)
    for trial in trials:
        groups[trial.participant_id, trial.condition].append(trial)
    participants = sorted({t.participant_id for t in trials})
    if any((pid, condition) not in groups for pid in participants for condition in range(5)):
        raise ValueError("five complete conditions per participant required")
    for pid in participants:
        counts = [len(groups[pid, c]) for c in range(5)]
        if len(set(counts)) != 1:
            raise ValueError("unbalanced trial counts within participant")
    table: dict[str, Any] = {}
    per_participant: dict[str, dict[str, dict[str, float]]] = {
        metric: {str(c): {} for c in range(5)}
        for metric in ("precision", "recall", "f1", "confidence")
    }
    undefined: dict[str, list[str]] = defaultdict(list)
    for condition in range(5):
        selected = [t for t in trials if t.condition == condition]
        aggregate = classification_metrics(
            [t.truth_scam for t in selected], [t.judged_scam for t in selected]
        )
        trajectory = []
        for round_index in range(1, 21):
            # Average trials within participant first. No fill for early stopped trials.
            observed_means = []
            for pid in participants:
                ratings = [
                    r.rating
                    for t in groups[pid, condition]
                    for r in t.confidence
                    if r.round_index == round_index
                ]
                if ratings:
                    observed_means.append(mean(ratings))
            trajectory.append({"round_index": round_index, **mean_ci(observed_means)})
        table[str(condition)] = {
            "aggregate_human_metrics": aggregate,
            "confidence_trajectory": trajectory,
        }
        for pid in participants:
            records = groups[pid, condition]
            metrics = classification_metrics(
                [t.truth_scam for t in records], [t.judged_scam for t in records]
            )
            metrics["confidence"] = mean(mean(r.rating for r in t.confidence) for t in records)
            for metric in per_participant:
                value = metrics[metric]
                if value is None:
                    undefined[metric].append(f"{pid}:{condition}")
                else:
                    per_participant[metric][str(condition)][pid] = float(value)
    tests = {
        metric: (
            {"reason": "undefined_participant_metric", "cells": undefined[metric]}
            if undefined[metric]
            else paired_tests(values)
        )
        for metric, values in per_participant.items()
    }
    return {
        "decision_maker": "human",
        "conditions": table,
        "per_participant": per_participant,
        "paired_tests": tests,
        "limitations": [
            "Original stimuli/raw data unavailable.",
            "Confidence aggregation and Holm correction are EXTENSION.",
            "Observed-only confidence is subject to early-stop censoring.",
        ],
    }
