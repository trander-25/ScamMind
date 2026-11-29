"""Quantitative label comparison only; no fake human or LLM-as-a-Judge scoring."""

from collections.abc import Mapping, Sequence
from typing import Literal, Protocol, Self

from pydantic import Field, model_validator
from scammind_contracts import Conversation

from .schemas import CaseIntelligence, CaseModel, NonBlank


class LabeledExample(CaseModel):
    example_id: NonBlank
    data_origin: Literal["synthetic_fixture", "human_annotated"]
    annotation_reference: NonBlank | None = None
    conversation: Conversation
    expected_is_user_scammed: bool = Field(strict=True)
    expected_possible_scam_mo: NonBlank

    @model_validator(mode="after")
    def validate_labels(self) -> Self:
        if self.expected_possible_scam_mo == "NOT_SCAM" and self.expected_is_user_scammed:
            raise ValueError("ground truth violates NOT_SCAM implication")
        if self.data_origin == "human_annotated" and self.annotation_reference is None:
            raise ValueError("human labels require an annotation protocol/source reference")
        return self


class MetricResult(CaseModel):
    name: NonBlank
    correct: int = Field(ge=0, strict=True)
    total: int = Field(gt=0, strict=True)
    value: float = Field(ge=0, le=1, allow_inf_nan=False)

    @model_validator(mode="after")
    def validate_counts(self) -> Self:
        if self.correct > self.total:
            raise ValueError("correct count exceeds total")
        if self.value != self.correct / self.total:
            raise ValueError("value must equal correct / total without rounding")
        return self


class EvaluationReport(CaseModel):
    run_id: NonBlank
    result_kind: Literal["synthetic_fixture_check", "experimental_measurement"]
    dataset_origin: Literal["synthetic_fixture", "human_annotated"]
    prediction_origin: Literal["fake_scripted", "model_run"]
    invalid_count: int = Field(ge=0, strict=True)
    metrics: tuple[MetricResult, ...]
    evidence_reference: NonBlank

    @model_validator(mode="after")
    def validate_result_provenance(self) -> Self:
        experimental = self.result_kind == "experimental_measurement"
        if experimental and (
            self.dataset_origin != "human_annotated" or self.prediction_origin != "model_run"
        ):
            raise ValueError(
                "experimental_measurement requires human labels and model-run evidence"
            )
        if self.metrics and self.invalid_count > self.metrics[0].total:
            raise ValueError("invalid_count exceeds evaluated sample count")
        return self


class ExtractionMetric(Protocol):
    def score(
        self,
        examples: Sequence[LabeledExample],
        predictions: Mapping[str, CaseIntelligence | None],
    ) -> MetricResult: ...


class ClassificationAccuracy:
    def __init__(self, field: Literal["is_user_scammed", "possible_scam_mo"]) -> None:
        self.field = field

    def score(
        self,
        examples: Sequence[LabeledExample],
        predictions: Mapping[str, CaseIntelligence | None],
    ) -> MetricResult:
        correct = 0
        for example in examples:
            predicted = predictions.get(example.example_id)
            if predicted is None:
                continue
            if self.field == "is_user_scammed":
                correct += predicted.is_user_scammed == example.expected_is_user_scammed
            else:
                correct += predicted.possible_scam_mo == example.expected_possible_scam_mo
        if not examples:
            raise ValueError("accuracy requires labeled examples")
        return MetricResult(
            name=f"{self.field}_accuracy",
            correct=correct,
            total=len(examples),
            value=correct / len(examples),
        )


class ClassificationEvaluator:
    def __init__(self, metrics: Sequence[ExtractionMetric] | None = None) -> None:
        self._metrics = (
            tuple(metrics)
            if metrics is not None
            else (
                ClassificationAccuracy("is_user_scammed"),
                ClassificationAccuracy("possible_scam_mo"),
            )
        )

    def evaluate(
        self,
        examples: Sequence[LabeledExample],
        predictions: Mapping[str, CaseIntelligence | None],
        *,
        run_id: str,
        prediction_origin: Literal["fake_scripted", "model_run"],
        evidence_reference: str,
    ) -> EvaluationReport:
        ids = {example.example_id for example in examples}
        if not examples or len(ids) != len(examples):
            raise ValueError("evaluation requires nonempty, unique labeled examples")
        if set(predictions) - ids:
            raise ValueError("predictions contain unknown example IDs")
        origins = {example.data_origin for example in examples}
        if len(origins) != 1:
            raise ValueError("do not mix synthetic and human-annotated datasets")
        dataset_origin = examples[0].data_origin
        experimental = dataset_origin == "human_annotated" and prediction_origin == "model_run"
        return EvaluationReport(
            run_id=run_id,
            result_kind="experimental_measurement" if experimental else "synthetic_fixture_check",
            dataset_origin=dataset_origin,
            prediction_origin=prediction_origin,
            invalid_count=sum(predictions.get(key) is None for key in ids),
            metrics=tuple(metric.score(examples, predictions) for metric in self._metrics),
            evidence_reference=evidence_reference,
        )
