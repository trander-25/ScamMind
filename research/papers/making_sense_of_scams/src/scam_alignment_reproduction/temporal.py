"""Prefix-only trailing summaries and explicitly heuristic pattern detection."""

import math
from collections.abc import Sequence
from statistics import mean

from .schemas import AlignmentPattern, AlignmentTrajectory, AnalysisConfig, WindowSummary


def ranks(values: Sequence[float]) -> tuple[float, ...]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        rank = (i + 1 + j) / 2
        for index in order[i:j]:
            result[index] = rank
        i = j
    return tuple(result)


def correlation(x: Sequence[float], y: Sequence[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    xm, ym = mean(x), mean(y)
    dx, dy = [v - xm for v in x], [v - ym for v in y]
    denominator = math.hypot(*dx) * math.hypot(*dy)
    return sum(a * b for a, b in zip(dx, dy, strict=True)) / denominator if denominator else None


def summarize(trajectory: AlignmentTrajectory, window: int = 5) -> WindowSummary | None:
    if window < 2:
        raise ValueError("window must be >=2")
    if not trajectory.scores:
        return None
    recent = trajectory.scores[-window:]
    observed = [(float(s.round_index), s.value) for s in recent if s.value is not None]
    x, y = [p[0] for p in observed], [p[1] for p in observed]
    slope = None
    if len(x) >= 2:
        xm, ym = mean(x), mean(y)
        slope = sum((a - xm) * (b - ym) for a, b in zip(x, y, strict=True)) / sum(
            (a - xm) ** 2 for a in x
        )
    return WindowSummary(
        level=trajectory.level,
        start_round=recent[0].round_index,
        end_round=recent[-1].round_index,
        observed_points=len(observed),
        mean=mean(y) if y else None,
        slope=slope,
        spearman=correlation(ranks(x), ranks(y)),
    )


def detect_patterns(
    trajectories: tuple[AlignmentTrajectory, ...],
    config: AnalysisConfig,
) -> tuple[AlignmentPattern, ...]:
    summaries = {t.level: summarize(t, config.recent_rounds) for t in trajectories}
    if len(summaries) != 4 or any(
        s is None or s.observed_points < config.recent_rounds or s.slope is None
        for s in summaries.values()
    ):
        return ()
    slopes = {k: s.slope for k, s in summaries.items() if s is not None}
    low = [slopes["lexical"], slopes["syntactic"]]
    high = [slopes["semantic"], slopes["situation"]]
    if not all(s is not None and s >= -config.low_slope_tolerance for s in low):
        return ()
    if not all(s is not None and s < -config.high_decline_threshold for s in high):
        return ()
    recent = trajectories[0].scores[-config.recent_rounds :]
    evidence = tuple(dict.fromkeys(e for s in recent for e in s.evidence_ids))
    return (
        AlignmentPattern(
            pattern_id="stable_surface_declining_meaning",
            start_round=recent[0].round_index,
            end_round=recent[-1].round_index,
            evidence_ids=evidence,
        ),
    )
