"""Separate speaker EMA states, S0=0, alpha*previous+(1-alpha)*embedding (P1 III.e p2)."""

import math
from collections.abc import Sequence

from ..schemas import DiscourseState
from .semantic import cosine, normalize


class SituationModel:
    def __init__(self, conversation_id: str, alpha: float) -> None:
        if not math.isfinite(alpha) or not 0 <= alpha <= 1:
            raise ValueError("alpha must be finite in [0,1]")
        self.alpha = alpha
        self.reset(conversation_id)

    def reset(self, conversation_id: str) -> None:
        if not conversation_id.strip():
            raise ValueError("conversation_id is required")
        self.state = DiscourseState(
            conversation_id=conversation_id, round_index=0, alpha=self.alpha, a=(), b=()
        )

    def update(
        self,
        conversation_id: str,
        round_index: int,
        a: Sequence[float],
        b: Sequence[float],
    ) -> float | None:
        if conversation_id != self.state.conversation_id:
            raise ValueError("conversation isolation violation; reset or create a fresh state")
        if round_index != self.state.round_index + 1:
            raise ValueError("rounds must be contiguous; replay/reset explicitly")
        left, right = normalize(a), normalize(b)
        if len(left) != len(right) or (self.state.a and len(left) != len(self.state.a)):
            raise ValueError("embedding dimension changed")
        previous_a = self.state.a or (0.0,) * len(left)
        previous_b = self.state.b or (0.0,) * len(right)
        next_a = tuple(
            self.alpha * x + (1 - self.alpha) * y for x, y in zip(previous_a, left, strict=True)
        )
        next_b = tuple(
            self.alpha * x + (1 - self.alpha) * y for x, y in zip(previous_b, right, strict=True)
        )
        score = cosine(next_a, next_b)
        # Commit both speaker states only after validation/calculation succeeded.
        self.state = DiscourseState(
            conversation_id=conversation_id,
            round_index=round_index,
            alpha=self.alpha,
            a=next_a,
            b=next_b,
        )
        return score

    def batch(
        self,
        conversation_id: str,
        pairs: Sequence[tuple[Sequence[float], Sequence[float]]],
    ) -> tuple[float | None, ...]:
        self.reset(conversation_id)
        return tuple(self.update(conversation_id, i, a, b) for i, (a, b) in enumerate(pairs, 1))
