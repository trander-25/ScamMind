"""Hand-checkable metric examples on neutral synthetic labels; never paper performance."""

import pytest
from prescam_reproduction.evaluation import (
    JudgeVerdict,
    StoredActionCase,
    abstention_report,
    evaluate_termination,
    judge_agreement,
    macro_action_metrics,
    score_action_case,
    temporal_consistency,
)
from prescam_reproduction.schemas import ScoredPrefix
from pydantic import ValidationError


def example(identity: str, turn: int, label: int, score: float | None) -> ScoredPrefix:
    return ScoredPrefix.model_validate(
        {
            "example": {
                "scam_id": identity,
                "round_index": turn,
                "total_rounds": 3,
                "label_binary": label,
                "text": "Neutral observation",
            },
            "score": score,
        }
    )


def test_roc_ap_and_fpr_calibrated_alert_are_distinct_metrics() -> None:
    predictions = [
        example("a", 1, 0, 0.1),
        example("a", 2, 1, 0.35),
        example("b", 1, 0, 0.4),
        example("b", 2, 1, 0.8),
    ]
    result = evaluate_termination(predictions, target_fpr=0.1)
    assert result["auc"] == pytest.approx(0.75)
    assert result["aupr"] == pytest.approx(5 / 6)
    assert result["achieved_fpr"] == 0
    assert result["at_mean_fired_only"] == 1
    assert result["firing_rate_all_cases"] == 0.5


def test_invalid_scores_and_nonfiring_cases_remain_in_coverage() -> None:
    result = evaluate_termination(
        [example("a", 1, 0, None), example("a", 2, 1, None)], target_fpr=0.1
    )
    assert result["n_labeled"] == 2 and result["n_valid"] == 0
    assert result["auc"] is None and result["n_cases"] == 1
    with pytest.raises(ValueError):
        evaluate_termination([example("a", 1, 0, 0.2)] * 2, target_fpr=0.1)
    with pytest.raises(ValidationError):
        example("a", 1, 0, float("inf"))


def test_action_judge_vectors_and_macro_denominators() -> None:
    case = StoredActionCase(
        case_id="n",
        ground_truth_actions=("Neutral A", "Neutral B"),
        predicted_actions=("Neutral A",),
        gold_pts=("Authority", "Liking"),
    )
    verdict = JudgeVerdict(
        action_hits=(True, False), precision_hits=(True,), pts_found=("Authority",)
    )
    result = score_action_case(case, verdict)
    assert result["action_hit_rate"] == 0.5 and result["precision"] == 1
    assert result["pt_hit_rate"] == 0.5 and result["temporal_order_evaluated"] is False
    assert macro_action_metrics([case], [verdict])["action_hit_rate_n_defined"] == 1
    with pytest.raises(ValueError):
        score_action_case(case, verdict.model_copy(update={"action_hits": (True,)}))
    with pytest.raises(ValidationError):
        JudgeVerdict.model_validate({"action_hits": [1], "precision_hits": [], "pts_found": []})


def test_agreement_orientation_is_explicit() -> None:
    result = judge_agreement([1, 1, 0, 0], [1, 0, 0, 0])
    assert result["agreement"] == 0.75 and result["cohen_kappa"] == 0.5
    assert result["precision"] == 1 and result["recall"] == 0.5
    assert result["f1"] == pytest.approx(2 / 3)


def test_extensions_do_not_claim_paper_semantics() -> None:
    assert temporal_consistency([2, 1, 3]) == 0.5
    result = abstention_report([True, False], [True, None])
    assert result["metric_provenance"] == "EXTENSION"
    assert result["coverage"] == 0.5 and result["accuracy_when_decided"] == 1
