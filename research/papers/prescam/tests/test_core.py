"""Small neutral structural fixtures; no upstream code, real reports or network execution."""

import json
from pathlib import Path
from typing import Any

import pytest
from prescam_reproduction.adapters import native_to_composite, shared_context
from prescam_reproduction.boundary import select_boundary
from prescam_reproduction.cli import mock_demo
from prescam_reproduction.evidence import grounding_report, locate_quote, verify_structure
from prescam_reproduction.forecasting import defensive_forecast
from prescam_reproduction.ingestion import (
    export_records,
    import_psyscam_record,
    import_sms_record,
    load_native,
    read_records,
)
from prescam_reproduction.llm import JsonProvider, ProviderTerminationScorer, parse_extraction
from prescam_reproduction.pipeline import StructuralizationPipeline
from prescam_reproduction.prefixes import build_prefixes, split_by_scam_id
from prescam_reproduction.privacy import require_processing_permission, sanitize_report
from prescam_reproduction.resources import ResourceDownload, acquire_resource
from prescam_reproduction.schemas import (
    NativeInstance,
    PaperStructure,
    ScamReport,
)
from prescam_reproduction.schemas import (
    PsychologicalTechnique as PT,
)
from prescam_reproduction.taxonomy import map_psyscam_labels
from prescam_reproduction.training import training_dry_run
from pydantic import ValidationError
from scammind_contracts import Conversation, ModelConfiguration
from scammind_llm_providers import FakeLLMProvider

BASE = Path(__file__).resolve().parents[1]


@pytest.fixture
def fixture() -> dict[str, Any]:
    return json.loads((BASE / "data/fixtures/neutral.json").read_text(encoding="utf-8"))


def adapter(responses: list[str]) -> tuple[JsonProvider, FakeLLMProvider]:
    provider = FakeLLMProvider(responses)
    return JsonProvider(
        provider, ModelConfiguration(provider_id="fake", model_id="neutral-test"), BASE / "prompts"
    ), provider


def native(fixture: dict[str, Any], identity: str = "neutral") -> NativeInstance:
    return NativeInstance(
        scam_id=identity,
        scam_type="Other",
        description=fixture["report"]["narrative"],
        num_engagement_rounds=3,
        scammed=1,
        scammed_reason="Neutral fixture target",
        **fixture["structure"],
    )


def test_taxonomy_mapping_preserves_known_difference() -> None:
    assert len(PT) == 9
    assert map_psyscam_labels(["Reciprocity", "Authority and Impersonation"]) == (
        PT.SOCIAL_NORMS,
        PT.AUTHORITY,
    )
    with pytest.raises(KeyError):
        map_psyscam_labels(["unrecognized label"])


def test_nullable_benign_structure_is_not_forced_to_contain_scam() -> None:
    empty = PaperStructure(initial_contact=None, engagement=(), outcome=None)
    assert empty.engagement == ()
    assert defensive_forecast((), context_present=True).status == "unknown"
    assert defensive_forecast((), context_present=False).status == "insufficient_context"


def test_exact_evidence_rejects_invention_and_reordered_rounds(fixture: dict[str, Any]) -> None:
    report = ScamReport.model_validate(fixture["report"])
    structure = PaperStructure.model_validate(fixture["structure"])
    assert verify_structure(report, structure).valid
    quote = locate_quote(report, "Neutral marker beta.")
    assert grounding_report(report, [quote])["exact_grounding_fraction"] == 1
    with pytest.raises(ValueError):
        locate_quote(report, "Unobserved marker")
    reordered = structure.model_copy(update={"engagement": tuple(reversed(structure.engagement))})
    assert not verify_structure(report, reordered).valid
    # A source-supported victim quote from a later round must not be silently aligned here.
    first = structure.engagement[0].model_copy(
        update={"victim_action_verbatim": "Neutral response beta."}
    )
    wrong_alignment = structure.model_copy(
        update={"engagement": (first, *structure.engagement[1:])}
    )
    assert not verify_structure(report, wrong_alignment).valid


def test_paper_profile_requires_supported_pt_and_source_text(fixture: dict[str, Any]) -> None:
    report = ScamReport.model_validate(fixture["report"])
    structure = PaperStructure.model_validate(fixture["structure"])
    empty_pt = structure.engagement[0].model_copy(update={"PTs": ()})
    changed = structure.model_copy(update={"engagement": (empty_pt,)})
    assert verify_structure(report, changed).issues[0].code == "missing_PT"
    duplicate = structure.model_copy(update={"engagement": (structure.engagement[0],) * 2})
    assert not verify_structure(report, duplicate).valid


@pytest.mark.parametrize("suffix", ["json", "jsonl", "csv"])
def test_local_loaders_leave_raw_unchanged(tmp_path: Path, suffix: str) -> None:
    path = tmp_path / f"input.{suffix}"
    row = {"scam_id": "n1", "description": "Neutral observation"}
    if suffix == "csv":
        path.write_text("scam_id,description\nn1,Neutral observation\n", encoding="utf-8")
    else:
        path.write_text(json.dumps([row] if suffix == "json" else row), encoding="utf-8")
    before = path.read_bytes()
    assert list(read_records(path)) == [row]
    assert path.read_bytes() == before


def test_duplicate_json_and_malformed_native_are_rejected(
    tmp_path: Path, fixture: dict[str, Any]
) -> None:
    path = tmp_path / "input.json"
    path.write_text('{"a":1,"a":2}')
    with pytest.raises(ValueError):
        list(read_records(path))
    row = native(fixture).model_dump(mode="json")
    row["num_engagement_rounds"] = 9
    path.write_text(json.dumps([row]))
    with pytest.raises(ValidationError):
        load_native(path)


def test_native_composite_mapping_has_explicit_field_names(fixture: dict[str, Any]) -> None:
    result = native_to_composite(native(fixture))
    assert result.original_narrative == fixture["report"]["narrative"]
    assert result.scam_category == "Other"
    assert "description" not in result.model_dump()


def test_psyscam_uses_safe_literal_mapping_not_eval(fixture: dict[str, Any]) -> None:
    provenance = ScamReport.model_validate(fixture["report"]).provenance
    record = {
        "scam_id": "related-neutral",
        "description": "Neutral context",
        "PTs": "{'Reciprocity': 'Neutral evidence'}",
    }
    mapped = import_psyscam_record(record, provenance)
    assert mapped.native_labels == ("Reciprocity",)
    assert mapped.techniques == (PT.SOCIAL_NORMS,)
    with pytest.raises((ValueError, SyntaxError)):
        import_psyscam_record({**record, "PTs": "__import__('os').getcwd()"}, provenance)


def test_redaction_never_marks_unreviewed_data_ready_for_llm(
    fixture: dict[str, Any], tmp_path: Path
) -> None:
    report = ScamReport.model_validate(fixture["report"])
    report = report.model_copy(
        update={"narrative": "Neutral contact tester@example.invalid +84 912 345 678"}
    )
    sanitized = sanitize_report(report)
    assert "tester@" not in sanitized.narrative
    assert report.narrative != sanitized.narrative
    assert sanitized.provenance.privacy_status == "automatically_redacted"
    with pytest.raises(ValueError):
        require_processing_permission(sanitized)
    with pytest.raises(ValueError):
        export_records(tmp_path / "blocked.jsonl", [sanitized])
    assert not (tmp_path / "blocked.jsonl").exists()


def test_export_does_not_overwrite_existing_private_output(
    fixture: dict[str, Any], tmp_path: Path
) -> None:
    report = ScamReport.model_validate(fixture["report"])
    target = tmp_path / "neutral.jsonl"
    export_records(target, [report])
    with pytest.raises(FileExistsError):
        export_records(target, [report])


@pytest.mark.parametrize("raw", ["NO", "RESULT: UNKNOWN", "Some text RESULT: YES"])
def test_invalid_extraction_never_becomes_no(raw: str) -> None:
    with pytest.raises(ValueError):
        parse_extraction(raw)


@pytest.mark.asyncio
async def test_reflection_invalid_candidate_retains_valid_original(fixture: dict[str, Any]) -> None:
    report = ScamReport.model_validate(fixture["report"])
    before = PaperStructure.model_validate(fixture["structure"])
    raw = before.model_dump(mode="json")
    raw["engagement"][0]["scammer_action_verbatim"] = "Unobserved marker"
    llm, provider = adapter(["RESULT: YES", before.model_dump_json(), json.dumps(raw)])
    result = await StructuralizationPipeline(llm).process(report)
    assert result.status == "accepted"
    assert result.audit is not None and result.audit.selection == "original_retained"
    assert result.audit.improvement == "not_established"
    assert len(provider.requests) == 3


@pytest.mark.asyncio
async def test_extraction_no_stops_without_structuralization(fixture: dict[str, Any]) -> None:
    llm, provider = adapter(["RESULT: NO"])
    result = await StructuralizationPipeline(llm).process(
        ScamReport.model_validate(fixture["report"])
    )
    assert result.status == "not_multi_round" and result.chain is None
    assert len(provider.requests) == 1


@pytest.mark.asyncio
async def test_duplicate_score_keys_and_missing_context_are_invalid() -> None:
    llm, provider = adapter(['{"risk_score":0.2,"risk_score":0.8}'])
    scorer = ProviderTerminationScorer(llm)
    empty = shared_context(Conversation(conversation_id="n", messages=()), observed_round_index=0)
    assert (await scorer.predict(empty)).status == "insufficient_context"
    assert len(provider.requests) == 0
    from scammind_contracts import ConversationMessage

    observed = shared_context(
        Conversation(
            conversation_id="n",
            messages=(
                ConversationMessage(message_id="n", role="user", content="Neutral observation"),
            ),
        ),
        observed_round_index=1,
    )
    assert (await scorer.predict(observed)).status == "invalid_output"


def test_prefix_no_future_leakage_and_case_split(fixture: dict[str, Any]) -> None:
    records = [native(fixture, str(i)) for i in range(5)]
    train, test = split_by_scam_id(records, test_fraction=0.2, seed=42)
    assert len(train) == 4 and len(test) == 1
    assert not {r.scam_id for r in train} & {r.scam_id for r in test}
    prefixes = build_prefixes(
        records[:1], min_rounds=3, scammed_only=True, positive_last_k=1, sampling="all", seed=42
    )
    assert [p.label_binary for p in prefixes] == [0, 1]
    assert "Neutral marker gamma" not in prefixes[0].text
    assert "Neutral recording ended" not in prefixes[0].text
    assert "total_rounds" not in prefixes[0].text


def test_boundary_is_first_crossing_with_explicit_abstention() -> None:
    assert select_boundary([(1, 0.9), (2, 0.99)], threshold=0.9).round_index == 1
    assert select_boundary([(1, None), (2, 0.4)], threshold=0.9).status == "insufficient_evidence"
    assert select_boundary([], threshold=0.9).status == "insufficient_context"
    with pytest.raises(ValueError):
        select_boundary([(2, 0.9), (1, 0.9)], threshold=0.9)
    with pytest.raises(ValueError):
        select_boundary([(1, float("nan"))], threshold=0.9)


def test_resource_hash_guard_and_path_boundary(tmp_path: Path) -> None:
    import hashlib

    target = tmp_path / "data/raw/prescam/test.json"
    target.parent.mkdir(parents=True)
    target.write_bytes(b"neutral")
    spec = ResourceDownload(
        resource_id="neutral",
        source_url="https://example.invalid/neutral",
        local_path="data/raw/prescam/test.json",
        sha256=hashlib.sha256(b"neutral").hexdigest(),
        max_bytes=100,
    )
    assert acquire_resource(spec, tmp_path)["status"] == "verified_existing"
    with pytest.raises(ValueError):
        acquire_resource(spec.model_copy(update={"sha256": "0" * 64}), tmp_path)
    with pytest.raises(ValueError):
        acquire_resource(spec.model_copy(update={"local_path": "README.md"}), tmp_path)


def test_offline_pipeline_integrates_all_components_and_training_is_only_dry_run(
    tmp_path: Path,
) -> None:
    output = tmp_path / "normalized.jsonl"
    result = mock_demo(BASE / "configs/default.yaml", output)
    assert result["result_origin"] == "MOCK_RESULT"
    assert result["pipeline_status"] == "accepted" and result["shared_fake_requests"] == 5
    assert "future_actions" not in json.dumps(result["defensive_forecast"])
    assert training_dry_run(BASE / "configs/models.yaml")["training_executed"] is False
    from prescam_reproduction.schemas import ScamKillChain

    restored = ScamKillChain.model_validate_json(output.read_text(encoding="utf-8").strip())
    assert len(restored.engagement) == 3


def test_sms_mixed_positive_label_does_not_become_verified_scam(fixture: dict[str, Any]) -> None:
    provenance = ScamReport.model_validate(fixture["report"]).provenance
    item = import_sms_record(
        {"message_id": "neutral-sms", "date": None, "message": "Neutral observation", "label": "1"},
        provenance,
    )
    assert item.interpretation == "spam_or_scam"
    assert "engagement" not in item.model_dump()
