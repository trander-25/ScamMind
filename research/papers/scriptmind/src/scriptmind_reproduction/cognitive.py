"""Balanced mixed-design summaries, uncorrected ANOVA; no participant data are simulated here."""

from collections import defaultdict
from importlib import import_module
from statistics import mean

from .schemas import CognitiveExperiment
from .statistics import descriptive


def cognitive_summary(experiment: CognitiveExperiment) -> dict[str, object]:
    groups = {p.participant_id: f"{p.cohort}:{p.condition}" for p in experiment.participants}
    cells: dict[str, list[float]] = defaultdict(list)
    for row in experiment.measurements:
        for field in ("suspicion", "anxiety", "relevance", "importance"):
            cells[f"{groups[row.participant_id]}:stage_{row.stage}:{field}"].append(
                float(getattr(row, field))
            )
    return {
        "result_origin": experiment.result_origin,
        "cells": {k: descriptive(v) for k, v in cells.items()},
    }


def repeated_measures_anova(
    experiment: CognitiveExperiment, *, field: str = "suspicion", include_group: bool = True
) -> dict[str, object]:
    """Standard complete balanced design. No GG correction/bootstrap/pairwise inference."""
    if field not in {"suspicion", "anxiety", "relevance", "importance"}:
        raise ValueError("unknown cognitive variable")
    participants = {
        p.participant_id: p.condition if include_group else "pooled"
        for p in experiment.participants
    }
    if not participants or any(p.cohort != "main" for p in experiment.participants):
        raise ValueError("nonempty main cohort required, exclude preliminary participants")
    values = {
        (m.participant_id, m.stage): float(getattr(m, field)) for m in experiment.measurements
    }
    if len(values) != len(participants) * 5:
        raise ValueError("complete five-stage measurements required for each participant")
    groups: dict[str, list[str]] = defaultdict(list)
    for participant_id, group_name in participants.items():
        groups[group_name].append(participant_id)
    if len({len(ids) for ids in groups.values()}) != 1 or min(map(len, groups.values())) < 2:
        raise ValueError("balanced groups with at least two participants each required")
    n = len(participants)
    k = 5
    g = len(groups)
    grand = mean(list(values.values()))
    subject = {p: mean([values[p, j] for j in range(1, 6)]) for p in participants}
    group = {a: mean([subject[p] for p in ids]) for a, ids in groups.items()}
    stage = {j: mean([values[p, j] for p in participants]) for j in range(1, 6)}
    group_stage = {
        (a, j): mean([values[p, j] for p in ids]) for a, ids in groups.items() for j in range(1, 6)
    }
    ss_stage = n * sum((stage[j] - grand) ** 2 for j in range(1, 6))
    ss_inter = sum(
        len(ids) * (group_stage[a, j] - group[a] - stage[j] + grand) ** 2
        for a, ids in groups.items()
        for j in range(1, 6)
    )
    ss_error = sum(
        (values[p, j] - subject[p] - group_stage[participants[p], j] + group[participants[p]]) ** 2
        for p in participants
        for j in range(1, 6)
    )
    df_error = (n - g) * (k - 1)
    if ss_error <= 1e-12:
        raise ValueError("residual variance is zero; F statistics undefined")
    ms_error = ss_error / df_error
    distribution = import_module("scipy.stats").f
    effects = {"stage": (ss_stage, k - 1)}
    if include_group and g > 1:
        effects["stage_x_group"] = (ss_inter, (g - 1) * (k - 1))
    return {
        "result_origin": experiment.result_origin,
        "method": "standard_balanced_uncorrected_ANOVA",
        "sphericity_correction": "none; not paper Greenhouse-Geisser replication",
        "effects": {
            name: {
                "f": (f_value := ss / df / ms_error),
                "df_num": df,
                "df_den": df_error,
                "p": float(distribution.sf(f_value, df, df_error)),
                "partial_eta_squared": ss / (ss + ss_error),
            }
            for name, (ss, df) in effects.items()
        },
    }
