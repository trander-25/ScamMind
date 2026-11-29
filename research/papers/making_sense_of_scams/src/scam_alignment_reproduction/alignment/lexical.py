"""Lexical unique-content-word Jaccard, P1 III.b p2. Tokenizer/stoplist UNDISCLOSED."""

from collections.abc import Collection

from ..interfaces import Tokenizer


def jaccard(a: set[str], b: set[str]) -> float | None:
    union = a | b
    return len(a & b) / len(union) if union else None


def lexical_alignment(
    a: str, b: str, tokenizer: Tokenizer, stopwords: Collection[str] = ()
) -> float | None:
    stop = {word.lower() for word in stopwords}
    left = {word.lower() for word in tokenizer.tokens(a.lower()) if word.lower() not in stop}
    right = {word.lower() for word in tokenizer.tokens(b.lower()) if word.lower() not in stop}
    return jaccard(left, right)
