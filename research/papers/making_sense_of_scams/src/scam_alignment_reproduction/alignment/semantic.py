"""L2-normalized cosine, P1 III.d p2. Undefined/invalid policy is EXTENSION."""

import math
from collections.abc import Sequence


def normalize(vector: Sequence[float]) -> tuple[float, ...]:
    values = tuple(float(value) for value in vector)
    if not values or not all(math.isfinite(value) for value in values):
        raise ValueError("embedding must be nonempty and finite")
    scale = max(abs(value) for value in values)
    if scale == 0:
        return values
    scaled = tuple(value / scale for value in values)
    norm = math.hypot(*scaled)
    return tuple(value / norm for value in scaled)


def cosine(a: Sequence[float], b: Sequence[float]) -> float | None:
    left, right = normalize(a), normalize(b)
    if len(left) != len(right):
        raise ValueError("embedding dimensions differ")
    if not any(left) or not any(right):
        return None
    return max(-1.0, min(1.0, math.fsum(x * y for x, y in zip(left, right, strict=True))))
