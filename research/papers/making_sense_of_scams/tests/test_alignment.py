import math
from collections.abc import Sequence

import pytest
from scam_alignment_reproduction.alignment import (
    SituationModel,
    cosine,
    lexical_alignment,
    normalize,
    syntactic_alignment,
)
from scam_alignment_reproduction.backends import RegexTokenizer


def test_unique_lowercase_stopword_jaccard() -> None:
    assert (
        lexical_alignment("THE cat cat dog", "a CAT bird", RegexTokenizer(), ("the", "a")) == 1 / 3
    )
    assert lexical_alignment("the", "a", RegexTokenizer(), ("the", "a")) is None
    assert lexical_alignment("cat", "", RegexTokenizer()) == 0


def test_syntax_uses_relation_label_sets() -> None:
    class Parser:
        def labels(self, text: str) -> Sequence[str]:
            return ["root", "nsubj", "root"] if text == "a" else ["root", "obj"]

    assert syntactic_alignment("a", "b", Parser()) == 1 / 3


@pytest.mark.parametrize(
    "a,b,expected",
    [
        ([3.0, 0.0], [2.0, 0.0], 1.0),
        ([1.0, 0.0], [-1.0, 0.0], -1.0),
        ([1.0, 0.0], [0.0, 1.0], 0.0),
        ([0.0, 0.0], [1.0, 0.0], None),
        ([1e308, 1e308], [1e308, 1e308], 1.0),
    ],
)
def test_cosine_contract(a: list[float], b: list[float], expected: float | None) -> None:
    result = cosine(a, b)
    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "a,b", [([], [1.0]), ([math.nan], [1.0]), ([math.inf], [1.0]), ([1.0], [1.0, 0.0])]
)
def test_invalid_embeddings_fail(a: list[float], b: list[float]) -> None:
    with pytest.raises(ValueError):
        cosine(a, b)


def test_ema_formula_atomicity_reset_and_conversation_isolation() -> None:
    model = SituationModel("x", 0.5)
    assert model.update("x", 1, [2.0, 0.0], [0.0, 3.0]) == 0
    assert model.state.a == (0.5, 0.0)
    before = model.state
    with pytest.raises(ValueError):
        model.update("x", 2, [1.0, 0.0], [math.nan, 0.0])
    assert model.state == before
    assert model.update("x", 2, [0.0, 1.0], [1.0, 0.0]) == pytest.approx(0.8)
    with pytest.raises(ValueError, match="isolation"):
        model.update("other", 3, [1.0, 0.0], [1.0, 0.0])
    pairs = [([2.0, 0.0], [0.0, 3.0]), ([0.0, 1.0], [1.0, 0.0])]
    assert model.batch("new", pairs) == pytest.approx((0.0, 0.8))
    assert model.state.conversation_id == "new"


def test_alpha_edges_and_first_round_cosine_invariance() -> None:
    a, b = [1.0, 1.0], [0.0, 1.0]
    for alpha in (0.0, 0.4, 0.999):
        assert SituationModel("x", alpha).update("x", 1, a, b) == pytest.approx(cosine(a, b))
    assert SituationModel("x", 1).update("x", 1, a, b) is None
    with pytest.raises(ValueError):
        SituationModel("x", math.nan)
    assert math.hypot(*normalize([3.0, 4.0])) == pytest.approx(1)
