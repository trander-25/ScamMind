"""Neutral structural fixtures only; no original conversations, models or network."""

import json
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from scammind_contracts import Conversation, ConversationMessage
from scriptmind_reproduction.cli import mock_demo
from scriptmind_reproduction.configuration import load_configuration
from scriptmind_reproduction.datasets import dataset_integrity, load_related_samples, load_split
from scriptmind_reproduction.evaluation import (
    aggregate_scores,
    classification_report,
    parse_judge_score,
)
from scriptmind_reproduction.inference import defensive_export
from scriptmind_reproduction.normalization import normalize_label, parse_output
from scriptmind_reproduction.schemas import (
    CognitiveProtocol,
    GroundTruth,
    InstructionSample,
    JudgeScore,
    Label,
    Prediction,
    TaskInput,
)
from scriptmind_reproduction.training import training_dry_run

BASE = Path(__file__).resolve().parents[1]


def sample(identity: str, label: Label, case: str | None = None) -> InstructionSample:
    target = GroundTruth(
        label=label,
        next_utterance="Neutral continuation" if label == Label.SCAM else None,
        rationale="Structural reference" if label == Label.SCAM else None,
    )
    return InstructionSample(
        sample_id=identity,
        case_id=case,
        split="fixture",
        conversation="Neutral context",
        ground_truth=target,
        origin="synthetic_fixture",
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("vishing", Label.SCAM), ("non_vishing", Label.NON_SCAM), ("non-scam", Label.NON_SCAM)],
)
def test_explicit_label_aliases(raw: str, expected: Label) -> None:
    assert normalize_label(raw) == expected


def test_unknown_label_is_not_a_negative() -> None:
    assert parse_output('{"label":"uncertain"}').error == "unknown_label"
    assert parse_output("mentions non_vishing but no JSON").error == "invalid_json"


def test_parser_preserves_raw_and_unwraps_fence() -> None:
    raw = '```json\n{"label":"non_vishing"}\n```'
    result = parse_output(raw)
    assert result.raw_text == raw
    assert result.parsed == {"label": "non_vishing"}
    assert result.prediction == Prediction(label=Label.NON_SCAM)
    assert "raw_text" not in result.model_dump()


@pytest.mark.parametrize(
    "raw",
    [
        '{"label":"scam"}',
        '{"label":"scam","label":"non_scam"}',
        '{"label":"non_scam"} {"label":"scam"}',
        '{"label":"non_scam","x":NaN}',
    ],
)
def test_invalid_or_ambiguous_predictions_remain_invalid(raw: str) -> None:
    assert parse_output(raw).prediction is None


def test_ground_truth_and_prediction_benign_contracts_differ() -> None:
    GroundTruth(label=Label.NON_SCAM, rationale="Benign explanation from Table 7")
    with pytest.raises(ValidationError):
        Prediction(label=Label.NON_SCAM, rationale="Not a Table 8 output")
    with pytest.raises(ValidationError):
        GroundTruth(label=Label.SCAM)


@pytest.mark.parametrize("keyed", [True, False])
def test_native_loader_read_only_and_schema_conversion(tmp_path: Path, keyed: bool) -> None:
    record = {
        "conversation": "Neutral context",
        "case": "c1",
        "extra": "preserved raw",
        "output": {"label": "non_vishing", "rationale": "Benign reference"},
    }
    path = tmp_path / "fixture.json"
    path.write_text(json.dumps({"s1": record} if keyed else [record]), encoding="utf-8")
    before = path.read_bytes()
    rows = load_split(path, split="fixture", origin="synthetic_fixture")
    assert rows[0].ground_truth.label == Label.NON_SCAM
    assert rows[0].case_id == "c1"
    assert path.read_bytes() == before


def test_related_fii_has_list_target_not_csid_object(tmp_path: Path) -> None:
    path = tmp_path / "related.json"
    path.write_text(json.dumps({"a": {"conversation": "Neutral", "intention": ["annotation"]}}))
    assert load_related_samples(path)["a"].intention == ("annotation",)
    with pytest.raises(ValidationError):
        load_split(path, split="test")


def test_integrity_detects_case_overlap_and_missing_identifiers() -> None:
    report = dataset_integrity(
        {"train": [sample("a", Label.NON_SCAM, "c")], "test": [sample("b", Label.NON_SCAM, "c")]}
    )
    assert report["cross_split_overlap"] == [
        {"left": "train", "right": "test", "exact_conversation_overlap": 1, "case_id_overlap": 1}
    ]
    assert dataset_integrity({})["case_leakage_verification"] == "incomplete_or_unverifiable"
    assert (
        dataset_integrity({"test": [sample("a", Label.NON_SCAM)]})["case_leakage_verification"]
        == "incomplete_or_unverifiable"
    )


def test_metrics_expose_both_denominators_and_missing_outputs() -> None:
    truth = [sample("p", Label.SCAM)] + [sample(str(i), Label.NON_SCAM) for i in range(3)]
    positive = Prediction(label=Label.SCAM, next_utterance="Neutral", rationale="Reference")
    report = classification_report(
        truth,
        {"p": positive, "0": positive, "1": Prediction(label=Label.NON_SCAM)},
        result_origin="MOCK_RESULT",
    )
    assert report["confusion_matrix"] == {"tp": 1, "tn": 1, "fp": 1, "fn": 0}
    assert report["accuracy_all_labeled"] == 0.5
    assert report["accuracy_valid_only"] == pytest.approx(2 / 3)
    assert report["false_positive_rate_valid_negatives"] == 0.5
    assert report["fp_fraction_all_negative_labels"] == pytest.approx(1 / 3)
    assert report["fp_proportion_all_labeled"] == 0.25
    assert report["invalid_count"] == 1
    with pytest.raises(ValueError):
        classification_report(truth, {"unmatched": positive}, result_origin="MOCK_RESULT")


@pytest.mark.parametrize("text", ["nan", "inf", "1.1", "score: 0.5"])
def test_judge_rejects_invalid_scalar(text: str) -> None:
    with pytest.raises(ValueError):
        parse_judge_score(text)


def test_judge_results_cannot_mix_mock_with_saved_scores() -> None:
    a = JudgeScore(sample_id="a", field="rationale", score=0.5, origin="MOCK_RESULT")
    b = a.model_copy(update={"sample_id": "b", "origin": "saved_judge_result"})
    assert aggregate_scores([a])["rationale"] == {"n": 1, "mean": 0.5}
    with pytest.raises(ValueError):
        aggregate_scores([a, b])


def test_defensive_boundary_and_missing_context() -> None:
    context = Conversation(
        conversation_id="c",
        messages=(ConversationMessage(message_id="m", role="user", content="Neutral context"),),
    )
    task = TaskInput(conversation=context)
    prediction = Prediction(label=Label.SCAM, next_utterance="Neutral", rationale="Unverified")
    result = defensive_export(task, prediction).model_dump(mode="json")
    assert "next_utterance" not in result
    assert result["verification_required"] is True
    assert result["payment_authorization"] == "not_provided"
    assert result["reviewed_context"][0]["message_id"] == "m"
    with pytest.raises(ValidationError):
        TaskInput(conversation=Conversation(conversation_id="empty", messages=()))


def test_configs_validate_missing_training_parameters_and_cohorts(tmp_path: Path) -> None:
    assert training_dry_run(BASE / "configs/training.yaml")["status"] == "BLOCKED"
    assert load_configuration(BASE / "configs/research.yaml").model.provider_id == "fake"
    raw = yaml.safe_load((BASE / "configs/cognitive_experiment.yaml").read_text())
    assert CognitiveProtocol.model_validate(raw).main_participants == 90
    raw["main_participants"] = 98
    with pytest.raises(ValidationError):
        CognitiveProtocol.model_validate(raw)
    config = yaml.safe_load((BASE / "configs/research.yaml").read_text())
    config["model"]["provider_id"] = "commercial"
    path = tmp_path / "invalid.yaml"
    path.write_text(yaml.safe_dump(config))
    with pytest.raises(ValidationError):
        load_configuration(path)


def test_mock_pipeline_with_shared_provider_and_judge() -> None:
    report = mock_demo(BASE / "configs/research.yaml")
    assert report.result_origin == "MOCK_RESULT"
    assert report.classification["n_labeled"] == 2
    assert report.classification["accuracy_all_labeled"] == 1
    assert report.judge_summary["rationale"] == {"n": 1, "mean": 0.75}
    assert report.interpretation == "structural_verification_not_research_performance"
