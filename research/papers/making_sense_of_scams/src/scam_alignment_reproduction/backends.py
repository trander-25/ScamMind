"""EXTENSION linguistic adapters. Fixtures never masquerade as pretrained model outputs."""

import hashlib
import importlib
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any


class RegexTokenizer:
    def tokens(self, text: str) -> Sequence[str]:
        return re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", text, flags=re.UNICODE)


class SuppliedFeatures:
    """Content-hash keyed features bind supplied vectors/labels to exact merged utterances."""

    def __init__(self, features: dict[str, dict[str, Any]]) -> None:
        self.features = features

    def _get(self, text: str) -> dict[str, Any]:
        key = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if key not in self.features:
            raise ValueError("features missing for utterance content hash")
        return self.features[key]

    def labels(self, text: str) -> Sequence[str]:
        value = self._get(text)["dependency_labels"]
        if not isinstance(value, list) or not all(isinstance(x, str) and x for x in value):
            raise ValueError("invalid supplied dependency label list")
        return tuple(value)

    def embed(self, text: str) -> Sequence[float]:
        value = self._get(text)["embedding"]
        if not isinstance(value, list) or not all(type(x) in (int, float) for x in value):
            raise ValueError("invalid supplied embedding list")
        return tuple(float(x) for x in value)


class LocalSpacyParser:
    def __init__(self, model_path: Path) -> None:
        if not model_path.is_dir():
            raise ValueError("spaCy model must be an existing local directory")
        self.nlp: Any = importlib.import_module("spacy").load(model_path)
        if "parser" not in self.nlp.pipe_names:
            raise ValueError("local spaCy pipeline has no dependency parser")

    def labels(self, text: str) -> Sequence[str]:
        return tuple(str(token.dep_) for token in self.nlp(text) if token.dep_)


class LocalSentenceEncoder:
    def __init__(self, model_path: Path) -> None:
        if not model_path.is_dir():
            raise ValueError("sentence encoder must be an existing local directory")
        self.model: Any = importlib.import_module("sentence_transformers").SentenceTransformer(
            str(model_path), local_files_only=True, trust_remote_code=False
        )

    def embed(self, text: str) -> Sequence[float]:
        values = self.model.encode(text, normalize_embeddings=True, show_progress_bar=False)
        return tuple(float(x) for x in values)
