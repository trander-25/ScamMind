import hashlib
from pathlib import Path

import pytest
from scam_alignment_reproduction.backends import RegexTokenizer, SuppliedFeatures
from scam_alignment_reproduction.cli import PACKAGE, load_config
from scam_alignment_reproduction.evaluation import (
    classification_metrics,
    evaluate_study,
    mean_ci,
    paired_tests,
    signed_rank,
)
from scam_alignment_reproduction.experiments import (
    balanced_assignments,
    export_experiment_1,
    run_experiment_1,
    run_record,
)
from scam_alignment_reproduction.schemas import (
    ConfidenceRating,
    Conversation,
    FinancialRequestAnnotation,
    Message,
    StudyTrial,
)


def test_ground_truth_metrics_and_statistics() -> None:
    metrics = classification_metrics([True, True, False, False], [True, False, True, False])
    assert [metrics[k] for k in ("precision", "recall", "f1")] == [0.5, 0.5, 0.5]
    assert classification_metrics([False], [False])["precision"] is None
    assert signed_rank([0.0, 0.0])["p"] == 1
    assert signed_rank([1.0] * 5)["p"] == pytest.approx(0.0625)
    ci = mean_ci([1.0, 2.0, 3.0])
    assert ci["mean"] == 2 and ci["lower"] < 2 < ci["upper"]
    assert mean_ci([1.0])["lower"] is None
    with pytest.raises(ValueError, match="IDs"):
        paired_tests({"0": {"a": 1}, "1": {"b": 1}, "2": {"a": 1}})


def test_human_evaluation_ablation_and_balanced_schedule() -> None:
    trials = []
    for pid in ("p1", "p2", "p3"):
        for condition in range(5):
            for case, truth in (("scam", True), ("benign", False)):
                trials.append(
                    StudyTrial(
                        participant_id=pid,
                        dialogue_id=f"synthetic-{condition}-{case}",
                        condition=condition,
                        truth_scam=truth,
                        judged_scam=truth,
                        final_round=1,
                        confidence=(ConfidenceRating(round_index=1, rating=condition + 1),),
                    )
                )
    result = evaluate_study(trials)
    assert result["decision_maker"] == "human"
    assert len(result["paired_tests"]["confidence"]["pairs"]) == 10
    assert result["conditions"]["0"]["confidence_trajectory"][1]["n"] == 0
    with pytest.raises(ValueError, match="five complete"):
        evaluate_study(trials[:-2])
    corrupted = trials[-10].model_copy(update={"truth_scam": False})
    with pytest.raises(ValueError, match="ground truth"):
        evaluate_study(trials[:-10] + [corrupted] + trials[-9:])
    assigned = balanced_assignments(["p1", "p2"], [f"d{i}" for i in range(20)], 7)
    assert all(sum(row["condition"] == c for row in assigned["p1"]) == 4 for c in range(5))


def test_experiment1_synthetic_integration_exports(tmp_path: Path) -> None:
    config = load_config(PACKAGE / "configs/offline.yaml")
    features = {}
    messages = []
    for i in range(82):
        text = f"synthetic content {i}"
        messages.append(Message(message_id=str(i), speaker="A" if i % 2 == 0 else "B", text=text))
        features[hashlib.sha256(text.encode()).hexdigest()] = {
            "embedding": [1.0, 0.0] if i % 2 == 0 else [1.0, 1.0],
            "dependency_labels": ["root", "nsubj"],
        }
    conversation = Conversation(
        conversation_id="synthetic40",
        messages=tuple(messages),
        source_sha256="a" * 64,
        context="FULL",
    )
    annotation = FinancialRequestAnnotation(
        conversation_id="synthetic40",
        source_sha256="a" * 64,
        annotator_id="synthetic-fixture",
        status="verified_financial_request",
        request_message_id="80",
        requesting_speaker="A",
    )
    backend = SuppliedFeatures(features)
    results, metrics = run_experiment_1(
        [(conversation, annotation)], config, RegexTokenizer(), backend, backend
    )
    assert len(results) == 1 and metrics["retained_conversations"] == 1
    assert metrics["situation"]["round_statistics"][0]["mean"] == pytest.approx(2**-0.5)
    report = run_record(
        "synthetic-test",
        "experiment_1",
        "synthetic_verification",
        config.model_dump(mode="json"),
        {"synthetic": "a" * 64},
        metrics,
        PACKAGE.parents[2],
    )
    export_experiment_1(report, tmp_path / "report", plots=True)
    assert (tmp_path / "report/trajectories.png").stat().st_size > 100
    assert len((tmp_path / "report/trajectories.csv").read_text().splitlines()) == 161
    with pytest.raises(ValueError, match="no eligible"):
        run_experiment_1([], config, RegexTokenizer(), backend, backend)
