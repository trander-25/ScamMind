"""Local import adapters; raw files are never modified and content is never logged."""

import ast
import csv
import hashlib
import json
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Literal, cast

from pydantic import Field

from .schemas import (
    DataProvenance,
    NativeInstance,
    PsychologicalTechnique,
    ResearchModel,
    ScamKillChain,
    ScamReport,
    Text,
)
from .taxonomy import map_psyscam_labels


class DatasetManifest(ResearchModel):
    dataset_id: Text
    dataset_name: Text
    source_url: Text
    source_version: Text
    license: Text
    access_date: Text
    checksum: str = Field(pattern=r"^[0-9a-f]{64}$")
    record_count: int = Field(ge=0)
    original_schema: dict[str, str]
    normalized_schema: Text
    preprocessing_steps: tuple[str, ...]
    privacy_status: Text
    usage_restrictions: tuple[str, ...]


class MalformedReportError(ValueError):
    """A source record lacks the data required to represent a report."""


class RelatedAnnotatedReport(ResearchModel):
    report: ScamReport
    techniques: tuple[PsychologicalTechnique, ...]
    native_labels: tuple[str, ...]
    mapping_note: Literal[
        "PsyScam labels mapped explicitly; Reciprocity is narrower than Evoking Social Norms"
    ] = "PsyScam labels mapped explicitly; Reciprocity is narrower than Evoking Social Norms"


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict) or not all(isinstance(k, str) for k in value):
        raise ValueError("dataset record must be an object with string keys")
    return cast(dict[str, object], value)


def unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


def read_records(path: Path) -> Iterator[dict[str, object]]:
    if path.is_dir():
        for child in sorted(path.iterdir()):
            if child.suffix.lower() in {".csv", ".json", ".jsonl"}:
                yield from read_records(child)
        return
    with path.open(encoding="utf-8-sig", newline="") as stream:
        if path.suffix.lower() == ".csv":
            yield from (_object(dict(row)) for row in csv.DictReader(stream))
        elif path.suffix.lower() == ".jsonl":
            for line in stream:
                if line.strip():
                    yield _object(json.loads(line, object_pairs_hook=unique_json_object))
        elif path.suffix.lower() == ".json":
            raw = json.load(stream, object_pairs_hook=unique_json_object)
            if isinstance(raw, list):
                yield from (_object(r) for r in raw)
            elif isinstance(raw, dict):
                if "description" in raw or "original_narrative" in raw:
                    yield _object(raw)
                else:
                    for key, value in raw.items():
                        record = _object(value).copy()
                        record.setdefault("scam_id", key)
                        yield record
            else:
                raise ValueError("JSON dataset must contain records")
        else:
            raise ValueError("unsupported local dataset format")


def load_native(path: Path) -> tuple[NativeInstance, ...]:
    return tuple(NativeInstance.model_validate(row) for row in read_records(path))


def read_hf_disk(path: Path, provenance: DataProvenance) -> Iterator[dict[str, object]]:
    """Optional local HF save_to_disk snapshot; no Hub requests or remote code."""
    from importlib import import_module

    if not path.is_dir() or not provenance.usage_authorized:
        raise ValueError("existing authorized local HF snapshot required")
    dataset = import_module("datasets").load_from_disk(str(path))
    if isinstance(dataset, Mapping):
        raise ValueError("select one explicit split, not a DatasetDict")
    for record in dataset:
        yield _object(record)


def import_bbb_record(record: Mapping[str, object], provenance: DataProvenance) -> ScamReport:
    # Explicit aliases accepted for local authorized CSV/JSON; not a claimed BBB bulk export schema.
    narrative = record.get("description", record.get("original_narrative"))
    identity = record.get("scam_id", record.get("report_id"))
    if not isinstance(narrative, str) or not isinstance(identity, (str, int)):
        raise MalformedReportError("local BBB adapter requires source ID and narrative")
    category = record.get("scam_type", record.get("scam_category"))
    return ScamReport(
        report_id=str(identity),
        narrative=narrative,
        category=category if isinstance(category, str) else None,
        provenance=provenance,
    )


class SMSObservation(ResearchModel):
    message_id: Text
    date: str | None
    message: Text = Field(repr=False)
    source_label: Literal["0", "1"]
    interpretation: Literal["legitimate", "spam_or_scam"]
    provenance: DataProvenance


def import_sms_record(record: Mapping[str, object], provenance: DataProvenance) -> SMSObservation:
    label = record.get("label")
    if label not in {"0", "1"}:
        raise ValueError("SMS adapter requires native CSV labels 0/1")
    return SMSObservation.model_validate(
        {
            "message_id": record.get("message_id"),
            "date": record.get("date"),
            "message": record.get("message"),
            "source_label": label,
            "interpretation": "legitimate" if label == "0" else "spam_or_scam",
            "provenance": provenance,
        }
    )


def import_psyscam_record(
    record: Mapping[str, object], provenance: DataProvenance
) -> RelatedAnnotatedReport:
    raw = record.get("PTs")
    if raw is None or raw == "" or raw == "nan":
        labels: list[str] = []
    else:
        value = ast.literal_eval(raw) if isinstance(raw, str) else raw
        if not isinstance(value, dict) or not all(isinstance(k, str) for k in value):
            raise ValueError("PsyScam PTs requires a literal label-to-evidence dictionary")
        labels = list(value)
    return RelatedAnnotatedReport(
        report=import_bbb_record(record, provenance),
        techniques=map_psyscam_labels(labels),
        native_labels=tuple(labels),
    )


def dataset_integrity(rows: Sequence[ScamReport]) -> dict[str, object]:
    ids = [r.report_id for r in rows]
    texts = [hashlib.sha256(r.narrative.strip().encode()).hexdigest() for r in rows]
    return {
        "record_count": len(rows),
        "duplicate_source_ids": len(ids) - len(set(ids)),
        "duplicate_exact_texts": len(texts) - len(set(texts)),
        "missing_categories": sum(r.category is None or not r.category.strip() for r in rows),
        "categories": dict(Counter(r.category for r in rows)),
        "privacy_states": dict(Counter(r.provenance.privacy_status for r in rows)),
        "limitation": "Exact hashes do not establish semantic deduplication or case independence.",
    }


def export_records(path: Path, records: Sequence[ScamReport]) -> None:
    from .privacy import require_processing_permission

    for record in records:
        require_processing_permission(record)
    _export_payloads(path, [record.model_dump(mode="json") for record in records])


def export_chains(path: Path, chains: Sequence[ScamKillChain]) -> None:
    from .privacy import require_provenance_permission

    for chain in chains:
        require_provenance_permission(chain.provenance)
    _export_payloads(path, [chain.model_dump(mode="json") for chain in chains])


def _export_payloads(path: Path, payloads: Sequence[dict[str, object]]) -> None:
    if any(part.lower() == "raw" for part in path.parts):
        raise ValueError("processed exports must stay outside raw directories")
    if path.suffix.lower() not in {".json", ".jsonl"}:
        raise ValueError("export supports JSON or JSONL")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        if path.suffix.lower() == ".jsonl":
            stream.write("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in payloads))
        elif path.suffix.lower() == ".json":
            stream.write(json.dumps(list(payloads), ensure_ascii=False, indent=2) + "\n")
        else:
            raise ValueError("export supports JSON or JSONL")
