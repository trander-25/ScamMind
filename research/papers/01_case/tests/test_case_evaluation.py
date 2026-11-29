from pathlib import Path

import pytest
from case_reproduction.composition import OfflineFixture
from case_reproduction.evaluation import ClassificationEvaluator, EvaluationReport, LabeledExample


def test_accuracy_denominator_and_synthetic_report(
    paper_root: Path, fixture: OfflineFixture
) -> None:
    examples = [
        LabeledExample.model_validate_json(line)
        for line in (paper_root / "examples/evaluation_fixture.jsonl")
        .read_text("utf-8")
        .splitlines()
    ]
    report = ClassificationEvaluator().evaluate(
        examples,
        {examples[0].example_id: fixture.extractor_responses[0]},
        run_id="fixture-count-check",
        prediction_origin="fake_scripted",
        evidence_reference="synthetic examples/evaluation_fixture.jsonl",
    )
    assert report.result_kind == "synthetic_fixture_check"
    assert report.invalid_count == 1
    assert all(
        metric.correct == 1 and metric.total == 2 and metric.value == 0.5
        for metric in report.metrics
    )
    assert EvaluationReport.model_validate_json(report.model_dump_json()) == report
    with pytest.raises(ValueError, match="unique"):
        ClassificationEvaluator().evaluate(
            [examples[0], examples[0]],
            {},
            run_id="duplicate",
            prediction_origin="fake_scripted",
            evidence_reference="fixture",
        )
