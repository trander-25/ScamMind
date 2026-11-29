"""Standard statistical utilities. Paper SR requires a supplied prediction-error SD."""

from collections import Counter, defaultdict
from collections.abc import Sequence
from importlib import import_module
from math import isfinite, sqrt
from statistics import mean, stdev

from .schemas import AnnotatedUtterance


def finite_values(values: Sequence[float], minimum: int = 2) -> list[float]:
    if len(values) < minimum or not all(isfinite(v) for v in values):
        raise ValueError("insufficient or non-finite observations")
    return list(values)


def descriptive(values: Sequence[float]) -> dict[str, float | int | None]:
    x = finite_values(values, 1)
    return {"n": len(x), "mean": mean(x), "sample_sd": stdev(x) if len(x) > 1 else None}


def pearson(left: Sequence[float], right: Sequence[float]) -> float:
    x, y = finite_values(left), finite_values(right)
    if len(x) != len(y):
        raise ValueError("paired vectors must have equal length")
    a, b = mean(x), mean(y)
    denom = sqrt(sum((v - a) ** 2 for v in x) * sum((v - b) ** 2 for v in y))
    if denom == 0:
        raise ValueError("correlation undefined for constant vectors")
    return sum((u - a) * (v - b) for u, v in zip(x, y, strict=True)) / denom


def cohens_kappa(left: Sequence[str], right: Sequence[str]) -> float:
    if not left or len(left) != len(right):
        raise ValueError("paired nonempty annotations required")
    n = len(left)
    a, b = Counter(left), Counter(right)
    observed = sum(u == v for u, v in zip(left, right, strict=True)) / n
    expected = sum(a[k] * b[k] for k in a.keys() | b.keys()) / n**2
    if expected == 1:
        raise ValueError("kappa undefined when expected agreement is one")
    return (observed - expected) / (1 - expected)


def standardized_residual(observed: float, predicted: float, prediction_error_sd: float) -> float:
    if not all(isfinite(x) for x in (observed, predicted, prediction_error_sd)):
        raise ValueError("residual inputs must be finite")
    if observed < 0 or predicted < 0 or prediction_error_sd <= 0:
        raise ValueError("nonnegative frequencies and positive prediction-error SD required")
    return (observed - predicted) / prediction_error_sd


def behavior_sequences(
    rows: Sequence[AnnotatedUtterance], catalog: set[str]
) -> dict[str, tuple[str, ...]]:
    grouped: dict[str, list[AnnotatedUtterance]] = defaultdict(list)
    seen: set[tuple[str, int]] = set()
    for row in rows:
        key = (row.case_id, row.position)
        if key in seen or row.intent_id not in catalog:
            raise ValueError("duplicate position or unknown taxonomy intent")
        if not row.intent_id.startswith(f"{row.scenario_id}-("):
            raise ValueError("intent/scenario mismatch in appendix_e5 profile")
        seen.add(key)
        grouped[row.case_id].append(row)
    return {
        case: tuple(r.intent_id for r in sorted(items, key=lambda r: r.position))
        for case, items in grouped.items()
    }


def observed_transitions(sequences: Sequence[Sequence[str]]) -> Counter[tuple[str, str]]:
    return Counter(
        pair for sequence in sequences for pair in zip(sequence, sequence[1:], strict=False)
    )


def independence_transition_report(sequences: Sequence[Sequence[str]]) -> list[dict[str, object]]:
    """REPRODUCTION ASSUMPTION: Pearson independence residual, not verified paper Eq.1 variance."""
    counts = observed_transitions(sequences)
    total = sum(counts.values())
    if total == 0:
        raise ValueError("at least one within-case transition required")
    outgoing: Counter[str] = Counter()
    incoming: Counter[str] = Counter()
    for (a, b), n in counts.items():
        outgoing[a] += n
        incoming[b] += n
    return [
        {
            "from_intent": a,
            "to_intent": b,
            "observed": counts[(a, b)],
            "expected": (expected := outgoing[a] * incoming[b] / total),
            "pearson_residual": standardized_residual(counts[(a, b)], expected, sqrt(expected)),
            "method": "independence_Pearson_assumption_not_paper_exact",
        }
        for a in sorted(outgoing)
        for b in sorted(incoming)
    ]


def independent_t_test(
    left: Sequence[float], right: Sequence[float], *, equal_var: bool
) -> dict[str, float | str]:
    x, y = finite_values(left), finite_values(right)
    result = import_module("scipy.stats").ttest_ind(x, y, equal_var=equal_var, nan_policy="raise")
    if not isfinite(float(result.statistic)) or not isfinite(float(result.pvalue)):
        raise ValueError("undefined t-test")
    pooled = ((len(x) - 1) * stdev(x) ** 2 + (len(y) - 1) * stdev(y) ** 2) / (len(x) + len(y) - 2)
    if pooled <= 0:
        raise ValueError("Cohen d undefined for zero pooled variance")
    return {
        "t": float(result.statistic),
        "p": float(result.pvalue),
        "df": float(result.df),
        "cohen_d": (mean(x) - mean(y)) / sqrt(pooled),
        "method": "Student" if equal_var else "Welch",
    }


def one_way_anova(groups: Sequence[Sequence[float]]) -> dict[str, float]:
    if len(groups) < 2:
        raise ValueError("at least two groups required")
    samples = [finite_values(g) for g in groups]
    result = import_module("scipy.stats").f_oneway(*samples)
    grand = mean([v for g in samples for v in g])
    ss_between = sum(len(g) * (mean(g) - grand) ** 2 for g in samples)
    ss_total = sum((v - grand) ** 2 for g in samples for v in g)
    if ss_total <= 0 or not isfinite(float(result.statistic)):
        raise ValueError("ANOVA undefined for this data")
    return {
        "f": float(result.statistic),
        "p": float(result.pvalue),
        "eta_squared": ss_between / ss_total,
    }
