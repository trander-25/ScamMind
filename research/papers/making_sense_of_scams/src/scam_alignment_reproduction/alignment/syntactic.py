"""Dependency RELATION LABEL SET Jaccard, P1 III.c p2; not POS/tree similarity."""

from ..interfaces import DependencyParser
from .lexical import jaccard


def syntactic_alignment(a: str, b: str, parser: DependencyParser) -> float | None:
    return jaccard(set(parser.labels(a)), set(parser.labels(b)))
