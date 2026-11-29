"""Explicit aliases; malformed output never becomes a valid inferred classification."""

import json
import re
from typing import NoReturn

from pydantic import JsonValue, ValidationError

from .schemas import Label, ParseOutcome, Prediction

LABEL_ALIASES = {
    "scam": Label.SCAM,
    "non_scam": Label.NON_SCAM,
    "vishing": Label.SCAM,
    "non_vishing": Label.NON_SCAM,
    "non-scam": Label.NON_SCAM,
}


def _reject_constant(value: str) -> NoReturn:
    raise ValueError("nonstandard JSON numeric constant")


def _unique_object(pairs: list[tuple[str, JsonValue]]) -> dict[str, JsonValue]:
    result: dict[str, JsonValue] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def normalize_label(value: str) -> Label:
    try:
        return LABEL_ALIASES[value.strip().lower()]
    except KeyError:
        raise ValueError("unrecognized research label") from None


def parse_output(raw: str) -> ParseOutcome:
    text = raw.strip()
    changes: list[str] = []
    fenced = re.fullmatch(r"```(?:json|python)?\s*\n?(.*?)\n?```", text, re.S | re.I)
    if fenced:
        text = fenced.group(1).strip()
        changes.append("markdown_fence_removed")
    try:
        try:
            parsed = json.loads(
                text, object_pairs_hook=_unique_object, parse_constant=_reject_constant
            )
        except json.JSONDecodeError:
            start = text.find("{")
            if start < 0:
                raise ValueError("no object") from None
            parsed, end = json.JSONDecoder(
                object_pairs_hook=_unique_object, parse_constant=_reject_constant
            ).raw_decode(text[start:])
            if "{" in text[start + end :]:
                raise ValueError("ambiguous multiple objects") from None
            changes.append("json_object_extracted")
        if not isinstance(parsed, dict):
            raise ValueError("output is not an object")
    except (ValueError, TypeError):
        return ParseOutcome(raw_text=raw, error="invalid_json", transformations=tuple(changes))
    label = parsed.get("label")
    if not isinstance(label, str):
        return ParseOutcome(raw_text=raw, parsed=parsed, error="invalid_schema")
    try:
        normalized = normalize_label(label)
    except ValueError:
        return ParseOutcome(raw_text=raw, parsed=parsed, error="unknown_label")
    if normalized.value != label:
        changes.append("explicit_label_alias")
    try:
        prediction = Prediction.model_validate({**parsed, "label": normalized})
    except ValidationError:
        return ParseOutcome(
            raw_text=raw, parsed=parsed, error="invalid_schema", transformations=tuple(changes)
        )
    return ParseOutcome(
        raw_text=raw, parsed=parsed, prediction=prediction, transformations=tuple(changes)
    )
