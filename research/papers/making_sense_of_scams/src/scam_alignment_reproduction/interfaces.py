"""Paper-local linguistic boundaries; no duplicate LLM provider interface."""

from collections.abc import Sequence
from typing import Protocol


class Tokenizer(Protocol):
    def tokens(self, text: str) -> Sequence[str]: ...


class DependencyParser(Protocol):
    def labels(self, text: str) -> Sequence[str]: ...


class EmbeddingProvider(Protocol):
    def embed(self, text: str) -> Sequence[float]: ...
