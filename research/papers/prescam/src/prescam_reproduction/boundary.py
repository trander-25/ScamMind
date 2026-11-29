"""Dynamic boundary selection is distinct from termination proximity estimation."""

from collections.abc import Sequence
from math import isfinite
from typing import Protocol

from .schemas import BoundaryResult, ObservedPrefix


class BoundaryScoreBackend(Protocol):
    def score(self, prefix: ObservedPrefix) -> float | None: ...


def select_boundary(
    scores: Sequence[tuple[int, float | None]], *, threshold: float
) -> BoundaryResult:
    if not isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be finite in [0,1]")
    indices = [t for t, _ in scores]
    if indices != sorted(set(indices)) or any(t < 1 for t in indices):
        raise ValueError("boundary scores require distinct chronological positive turn indices")
    for _, score in scores:
        if score is not None and (not isfinite(score) or not 0 <= score <= 1):
            raise ValueError("invalid boundary score")
    for t, score in scores:
        if score is not None and score >= threshold:
            return BoundaryResult(
                status="selected", round_index=t, context_confidence=score, threshold=threshold
            )
    valid = [s for _, s in scores if s is not None]
    return BoundaryResult(
        status="insufficient_evidence" if scores else "insufficient_context",
        round_index=None,
        context_confidence=max(valid) if valid else None,
        threshold=threshold,
    )


class DynamicBoundary:
    def __init__(self, backend: BoundaryScoreBackend, *, threshold: float) -> None:
        self.backend, self.threshold = backend, threshold

    def select(self, prefixes: Sequence[ObservedPrefix]) -> BoundaryResult:
        if len({p.report_id for p in prefixes}) > 1:
            raise ValueError("boundary selection accepts one case at a time")
        return select_boundary(
            [(p.round_index, self.backend.score(p)) for p in prefixes if p.conversation.messages],
            threshold=self.threshold,
        )
