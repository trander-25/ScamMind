"""Task 1 adapters and optional classical training; no fitting/model downloads on import."""

from collections.abc import Sequence
from importlib import import_module
from typing import Any, Literal, Protocol

from scammind_contracts import EvidenceReference

from .schemas import ObservedPrefix, PrefixExample, TerminationPrediction

Method = Literal[
    "position_only",
    "tfidf",
    "mlp_tfidf",
    "mlp_embed",
    "bilstm",
    "transformer",
    "hierarchical",
    "bert",
    "roberta",
]


class ProbabilityBackend(Protocol):
    def scores(self, texts: Sequence[str], positions: Sequence[int]) -> Sequence[float | None]: ...


class TerminationModelAdapter:
    """Shared task boundary for classical/neural backends; inject an actual trained backend."""

    def __init__(self, backend: ProbabilityBackend, *, method: Method, model_id: str) -> None:
        self.backend, self.method, self.model_id = backend, method, model_id

    def predict(self, prefix: ObservedPrefix) -> TerminationPrediction:
        if not prefix.conversation.messages:
            return TerminationPrediction(
                report_id=prefix.report_id,
                score=None,
                status="insufficient_context",
                model_id=self.model_id,
            )
        scores = list(
            self.backend.scores(
                ["\n".join(m.content for m in prefix.conversation.messages)], [prefix.round_index]
            )
        )
        if len(scores) != 1:
            raise ValueError("backend must return exactly one score per prefix")
        score = scores[0]
        return TerminationPrediction(
            report_id=prefix.report_id,
            score=score,
            status="predicted" if score is not None else "unavailable",
            model_id=self.model_id,
            evidence=tuple(
                EvidenceReference(
                    conversation_id=prefix.conversation.conversation_id, message_id=m.message_id
                )
                for m in prefix.conversation.messages
            ),
        )


class ClassicalBackend:
    def __init__(self, estimator: Any, *, position_only: bool) -> None:
        self.estimator, self.position_only = estimator, position_only

    def scores(self, texts: Sequence[str], positions: Sequence[int]) -> Sequence[float | None]:
        if len(texts) != len(positions):
            raise ValueError("unaligned backend inputs")
        features = [[i] for i in positions] if self.position_only else list(texts)
        classes = list(self.estimator.classes_)
        positive = classes.index(1)
        return [float(row[positive]) for row in self.estimator.predict_proba(features)]


def train_classical(
    examples: Sequence[PrefixExample],
    *,
    method: Literal["position_only", "tfidf"],
    max_features: int,
    ngram_range: tuple[int, int],
    sublinear_tf: bool,
    regularization_c: float,
    max_iter: int,
) -> ClassicalBackend:
    """Explicit future-authorized training function; never invoked by tests/demo/dry-run."""
    if not examples or {x.label_binary for x in examples} != {0, 1}:
        raise ValueError("both classes required for logistic regression")
    pipeline = import_module("sklearn.pipeline").Pipeline
    classifier = import_module("sklearn.linear_model").LogisticRegression(
        C=regularization_c, max_iter=max_iter
    )
    if method == "position_only":
        estimator = pipeline(
            [
                ("scale", import_module("sklearn.preprocessing").StandardScaler()),
                ("classifier", classifier),
            ]
        )
        estimator.fit([[e.round_index] for e in examples], [e.label_binary for e in examples])
    else:
        vectorizer = import_module("sklearn.feature_extraction.text").TfidfVectorizer(
            max_features=max_features, ngram_range=ngram_range, sublinear_tf=sublinear_tf
        )
        estimator = pipeline([("vectorizer", vectorizer), ("classifier", classifier)])
        estimator.fit([e.text for e in examples], [e.label_binary for e in examples])
    return ClassicalBackend(estimator, position_only=method == "position_only")
