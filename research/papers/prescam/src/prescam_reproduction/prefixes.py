"""Paper/source benchmark prefixes; future length is evaluation metadata, never model input."""

import random
from collections.abc import Sequence
from math import ceil
from typing import Literal

from .schemas import NativeInstance, PrefixExample


def build_prefixes(
    records: Sequence[NativeInstance],
    *,
    min_rounds: int,
    scammed_only: bool,
    positive_last_k: int,
    sampling: Literal["all", "pair"],
    seed: int,
) -> tuple[PrefixExample, ...]:
    if min_rounds < 2 or positive_last_k < 1:
        raise ValueError("invalid prefix construction settings")
    rng = random.Random(seed)
    result: list[PrefixExample] = []
    for record in records:
        n = len(record.engagement)
        if n < min_rounds or (scammed_only and record.scammed != 1):
            continue
        positives = list(range(max(1, n - positive_last_k), n))
        negatives = list(range(1, max(1, n - positive_last_k)))
        if sampling == "pair":
            selected = (
                [rng.choice(positives), rng.choice(negatives)] if positives and negatives else []
            )
        else:
            selected = list(range(1, n))
        for t in selected:
            lines = [f"Scam type: {record.scam_type}"]
            if record.initial_contact:
                lines.append(f"Initial contact: {record.initial_contact}")
            for i, row in enumerate(record.engagement[:t], 1):
                parts = []
                if row.scammer_action:
                    parts.append(f"Scammer: {row.scammer_action}")
                if row.victim_action:
                    parts.append(f"Victim: {row.victim_action}")
                if parts:
                    lines.append(f"Round {i}: {' | '.join(parts)}")
            result.append(
                PrefixExample(
                    scam_id=record.scam_id,
                    round_index=t,
                    total_rounds=n,
                    label_binary=1 if t >= n - positive_last_k else 0,
                    text="\n".join(lines),
                )
            )
    return tuple(result)


def split_by_scam_id(
    records: Sequence[NativeInstance], *, test_fraction: float, seed: int
) -> tuple[tuple[NativeInstance, ...], tuple[NativeInstance, ...]]:
    if not 0 < test_fraction < 1:
        raise ValueError("test fraction must be in (0,1)")
    ids = sorted({r.scam_id for r in records})
    if len(ids) != len(records) or len(ids) < 2:
        raise ValueError("unique source IDs and at least two cases required")
    random.Random(seed).shuffle(ids)
    n_test = ceil(len(ids) * test_fraction)
    if n_test == len(ids):
        raise ValueError("split leaves no training cases")
    test = set(ids[:n_test])
    return (
        tuple(r for r in records if r.scam_id not in test),
        tuple(r for r in records if r.scam_id in test),
    )
