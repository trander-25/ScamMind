"""Observed-report extraction, reflection audit and deterministic acceptance boundaries."""

import hashlib
from typing import Literal

from .evidence import normalize_chain, verify_structure
from .llm import JsonProvider, parse_extraction
from .privacy import require_processing_permission
from .schemas import PaperStructure, PipelineResult, ReflectionAudit, ScamReport


def _digest(structure: PaperStructure) -> str:
    return hashlib.sha256(structure.model_dump_json().encode()).hexdigest()


class StructuralizationPipeline:
    def __init__(self, adapter: JsonProvider, *, reflection: bool = True) -> None:
        self.adapter, self.reflection = adapter, reflection

    async def process(self, report: ScamReport) -> PipelineResult:
        require_processing_permission(report)
        origin: Literal["MOCK_RESULT", "authorized_processing"] = (
            "MOCK_RESULT" if self.adapter.model.provider_id == "fake" else "authorized_processing"
        )
        if report.interaction_hint is not None:
            return PipelineResult(result_origin=origin, status=report.interaction_hint)
        payload: dict[str, object] = {"report": report.narrative, "category": report.category}
        try:
            multi_round = parse_extraction(await self.adapter.text("extraction", payload))
            if not multi_round:
                return PipelineResult(result_origin=origin, status="not_multi_round")
            before = await self.adapter.structured("structuralization", payload, PaperStructure)
        except (ValueError, TypeError) as error:
            return PipelineResult(
                result_origin=origin, status="invalid_output", error_type=type(error).__name__
            )
        before_check = verify_structure(report, before)
        after, after_check, selection = before, before_check, "original_retained"
        error_type = None
        if self.reflection:
            try:
                candidate = await self.adapter.structured(
                    "reflection",
                    {**payload, "previous_result": before.model_dump(mode="json")},
                    PaperStructure,
                )
                candidate_check = verify_structure(report, candidate)
                after, after_check = candidate, candidate_check
                selection = (
                    "reviewed"
                    if candidate_check.valid
                    else "original_retained"
                    if before_check.valid
                    else "rejected"
                )
            except (ValueError, TypeError) as error:
                error_type = type(error).__name__
                selection = "original_retained" if before_check.valid else "rejected"
        selected = after if selection == "reviewed" else before
        changed = tuple(
            key for key in type(before).model_fields if getattr(before, key) != getattr(after, key)
        )
        audit = ReflectionAudit.model_validate(
            {
                "before_sha256": _digest(before),
                "after_sha256": _digest(after),
                "changed_fields": changed,
                "before_validation": before_check,
                "after_validation": after_check,
                "selection": selection,
            }
        )
        if not verify_structure(report, selected).valid:
            return PipelineResult(
                result_origin=origin, status="invalid_output", audit=audit, error_type=error_type
            )
        if not selected.engagement:
            return PipelineResult(
                result_origin=origin, status="insufficient_information", audit=audit
            )
        return PipelineResult(
            result_origin=origin,
            status="accepted",
            structure=selected,
            chain=normalize_chain(report, selected),
            audit=audit,
            error_type=error_type,
        )
