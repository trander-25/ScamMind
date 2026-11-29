"""Read-only native CSID loading and privacy-preserving aggregate integrity reports."""

import hashlib
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal

from .normalization import normalize_label
from .schemas import GroundTruth, InstructionSample, LawOrderSample, NativeSample


def load_related_samples(path: Path) -> dict[str, LawOrderSample]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("related Law&Order sample format must be a keyed object")
    return {str(key): LawOrderSample.model_validate(value) for key, value in raw.items()}


def load_split(
    path: Path,
    *,
    split: Literal["train", "dev", "test", "fixture"],
    origin: Literal["original_dataset", "synthetic_fixture"] = "original_dataset",
) -> tuple[InstructionSample, ...]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        entries = list(raw.items())
    elif isinstance(raw, list):
        entries = [(str(i), item) for i, item in enumerate(raw)]
    else:
        raise ValueError("native dataset must be keyed object or list of records")
    samples: list[InstructionSample] = []
    for sample_id, value in entries:
        native = NativeSample.model_validate(value)
        samples.append(
            InstructionSample(
                sample_id=str(sample_id),
                case_id=str(native.case) if native.case is not None else None,
                split=split,
                conversation=native.conversation,
                origin=origin,
                ground_truth=GroundTruth(
                    label=normalize_label(native.output.label),
                    next_utterance=native.output.next_utterance,
                    rationale=native.output.rationale,
                ),
            )
        )
    return tuple(samples)


def dataset_integrity(splits: Mapping[str, Sequence[InstructionSample]]) -> dict[str, object]:
    labels: dict[str, dict[str, int]] = {}
    duplicate_within: dict[str, int] = {}
    hashes: dict[str, set[str]] = {}
    cases: dict[str, set[str]] = {}
    coverage: dict[str, dict[str, int]] = {}
    for name, samples in splits.items():
        ids = [s.sample_id for s in samples]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate sample_id within a split")
        digests = [hashlib.sha256(s.conversation.strip().encode()).hexdigest() for s in samples]
        hashes[name] = set(digests)
        duplicate_within[name] = len(digests) - len(set(digests))
        labels[name] = dict(Counter(s.ground_truth.label.value for s in samples))
        cases[name] = {s.case_id for s in samples if s.case_id is not None}
        coverage[name] = {
            "total": len(samples),
            "with_case_id": sum(s.case_id is not None for s in samples),
        }
    cross: list[dict[str, object]] = []
    names = list(splits)
    for i, left in enumerate(names):
        for right in names[i + 1 :]:
            cross.append(
                {
                    "left": left,
                    "right": right,
                    "exact_conversation_overlap": len(hashes[left] & hashes[right]),
                    "case_id_overlap": len(cases[left] & cases[right]),
                }
            )
    complete = bool(coverage) and all(
        c["total"] == c["with_case_id"] and c["total"] > 0 for c in coverage.values()
    )
    return {
        "split_sizes": {k: len(v) for k, v in splits.items()},
        "label_counts": labels,
        "duplicate_conversations_within": duplicate_within,
        "case_id_coverage": coverage,
        "cross_split_overlap": cross,
        "case_leakage_verification": "identifiers_checked"
        if complete
        else "incomplete_or_unverifiable",
        "limitation": "Exact-text/ID checks do not prove absence of prefix or semantic leakage.",
    }
