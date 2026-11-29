"""Stored-prediction evaluation; explicit denominators, no invented semantic judge."""

from collections.abc import Mapping, Sequence
from math import isfinite
from typing import Literal, Protocol
from uuid import uuid4

from scammind_contracts import ConversationMessage, ModelConfiguration, ModelRequest
from scammind_llm_providers import LLMProvider

from .schemas import InstructionSample, JudgeInput, JudgeScore, Label, ParseOutcome, Prediction


def classification_report(
    truth: Sequence[InstructionSample],
    predictions: Mapping[str, Prediction | ParseOutcome | None],
    *,
    result_origin: Literal["MOCK_RESULT", "saved_prediction_evaluation"],
) -> dict[str, object]:
    ids = {s.sample_id for s in truth}
    if not truth or len(ids) != len(truth) or set(predictions) - ids:
        raise ValueError("nonempty unique truth IDs and aligned prediction IDs required")
    tp = tn = fp = fn = invalid = 0
    for sample in truth:
        value = predictions.get(sample.sample_id)
        pred = value.prediction if isinstance(value, ParseOutcome) else value
        if pred is None:
            invalid += 1
            continue
        positive = sample.ground_truth.label == Label.SCAM
        predicted_positive = pred.label == Label.SCAM
        tp += positive and predicted_positive
        tn += not positive and not predicted_positive
        fp += not positive and predicted_positive
        fn += positive and not predicted_positive
    n = len(truth)
    negatives = sum(s.ground_truth.label == Label.NON_SCAM for s in truth)
    positives = n - negatives
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None
    return {
        "result_origin": result_origin,
        "n_labeled": n,
        "n_valid": n - invalid,
        "confusion_matrix": {"tp": tp, "tn": tn, "fp": fp, "fn": fn},
        "invalid_count": invalid,
        "accuracy_all_labeled": (tp + tn) / n,
        "accuracy_valid_only": (tp + tn) / (n - invalid) if n > invalid else None,
        "precision_valid_only": precision,
        "recall_valid_only": recall,
        "f1_valid_only": f1,
        "fp_proportion_all_labeled": fp / n,
        "fn_proportion_all_labeled": fn / n,
        "n_negative_labels": negatives,
        "n_positive_labels": positives,
        "false_positive_rate_valid_negatives": fp / (fp + tn) if fp + tn else None,
        "false_negative_rate_valid_positives": fn / (tp + fn) if tp + fn else None,
        "fp_fraction_all_negative_labels": fp / negatives if negatives else None,
        "fn_fraction_all_positive_labels": fn / positives if positives else None,
        "parsing_failure_rate": invalid / n,
        "paper_fp_fn_denominator": "UNVERIFIED; both count/N and class-conditional rates exposed",
        "invalid_policy": "Invalid/missing remains unclassified; no guessed label.",
    }


class SemanticJudge(Protocol):
    async def score(self, item: JudgeInput) -> JudgeScore: ...


def parse_judge_score(text: str) -> float:
    score = float(text.strip())
    if not isfinite(score) or not 0 <= score <= 1:
        raise ValueError("judge score must be finite and in [0,1]")
    return score


class ProviderJudge:
    """Inject fake only in this task; source prompt reference is Table 15, never import upstream."""

    def __init__(
        self,
        provider: LLMProvider,
        model: ModelConfiguration,
        prompt: str,
        *,
        origin: Literal["MOCK_RESULT", "saved_judge_result"],
    ) -> None:
        self._provider, self._model, self._prompt, self._origin = provider, model, prompt, origin

    async def score(self, item: JudgeInput) -> JudgeScore:
        request = ModelRequest(
            request_id=uuid4().hex,
            configuration=self._model,
            messages=(
                ConversationMessage(message_id="system", role="system", content=self._prompt),
                ConversationMessage(
                    message_id="comparison",
                    role="user",
                    content=(
                        f"Field: {item.field}\nReference:\n{item.reference}"
                        f"\nCandidate:\n{item.candidate}"
                    ),
                ),
            ),
        )
        response = await self._provider.generate(request)
        return JudgeScore(
            sample_id=item.sample_id,
            field=item.field,
            score=parse_judge_score(response.content),
            origin=self._origin,
        )


def aggregate_scores(scores: Sequence[JudgeScore]) -> dict[str, object]:
    if len({s.origin for s in scores}) > 1:
        raise ValueError("mock and saved judge results must be reported separately")
    keys = [(s.sample_id, s.field) for s in scores]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate judge score")
    return {
        field: {"n": len(values), "mean": sum(values) / len(values) if values else None}
        for field in ("next_utterance", "rationale")
        for values in [[s.score for s in scores if s.field == field]]
    }
