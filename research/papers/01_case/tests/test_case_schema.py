import json
from pathlib import Path

import pytest
from case_reproduction.information_extractor import validate_extraction
from case_reproduction.schemas import CaseIntelligence
from pydantic import ValidationError

VALID: dict[str, object] = {
    "is_user_scammed": True,
    "possible_scam_mo": "FAKE_LOTTERY",
    "conversation_summary": "Synthetic user reports paying to claim a prize.",
}


@pytest.mark.parametrize(
    "changes",
    [
        {"is_user_scammed": "true"},
        {"is_user_scammed": 1},
        {"possible_scam_mo": "NOT_SCAM"},
        {"possible_scam_mo": " "},
        {"conversation_summary": "\t"},
        {"unpublished_extra_field": "not part of subset"},
    ],
)
def test_invalid_published_subset(changes: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        CaseIntelligence.model_validate({**VALID, **changes})


def test_subset_is_open_and_does_not_invent_converse_constraint() -> None:
    output = CaseIntelligence.model_validate({**VALID, "possible_scam_mo": "UNPUBLISHED_MO"})
    assert output.possible_scam_mo == "UNPUBLISHED_MO"
    assert "scam_origin_surface" not in output.model_dump(exclude_none=True)
    assert not CaseIntelligence.model_validate({**VALID, "is_user_scammed": False}).is_user_scammed
    with pytest.raises(ValidationError):
        CaseIntelligence.model_validate({"is_user_scammed": False})


def test_schema_snapshot_and_optional_word_cap(paper_root: Path) -> None:
    snapshot = json.loads((paper_root / "schemas/case_intelligence.schema.json").read_text("utf-8"))
    assert snapshot == CaseIntelligence.model_json_schema()
    assert snapshot["then"]["properties"]["is_user_scammed"] == {"const": False}
    output = CaseIntelligence.model_validate(VALID)
    assert validate_extraction(output, max_summary_words=None) == output
    with pytest.raises(ValueError, match="word limit"):
        validate_extraction(output, max_summary_words=2)
