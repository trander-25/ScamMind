"""Small hand-computable statistical examples; never participant data from the paper."""

from math import sqrt

import pytest
from scriptmind_reproduction.cognitive import cognitive_summary, repeated_measures_anova
from scriptmind_reproduction.schemas import (
    AnnotatedUtterance,
    CognitiveExperiment,
    Participant,
    StageMeasurement,
)
from scriptmind_reproduction.statistics import (
    behavior_sequences,
    cohens_kappa,
    independence_transition_report,
    independent_t_test,
    observed_transitions,
    one_way_anova,
    pearson,
    standardized_residual,
)


def test_agreement_correlation_and_explicit_residual_sd() -> None:
    assert cohens_kappa(list("AABB"), list("ABBB")) == 0.5
    assert pearson([1, 2, 3], [2, 4, 6]) == 1
    assert standardized_residual(10, 4, 2) == 3
    with pytest.raises(ValueError):
        standardized_residual(10, 4, 0)
    with pytest.raises(ValueError):
        pearson([1, 1], [1, 2])
    with pytest.raises(ValueError):
        cohens_kappa(["A"], ["A"])


def test_transitions_never_cross_cases_and_catalog_is_enforced() -> None:
    def row(case: str, pos: int, intent: str) -> AnnotatedUtterance:
        return AnnotatedUtterance(
            case_id=case,
            position=pos,
            speaker="scammer",
            utterance="Neutral annotation",
            scenario_id=1,
            intent_id=intent,
        )

    rows = [row("a", 2, "1-(2)"), row("b", 0, "1-(1)"), row("a", 1, "1-(1)")]
    sequences = behavior_sequences(rows, {"1-(1)", "1-(2)"})
    assert sequences["a"] == ("1-(1)", "1-(2)")
    assert observed_transitions(list(sequences.values())) == {("1-(1)", "1-(2)"): 1}
    report = independence_transition_report(list(sequences.values()))
    assert report[0]["method"] == "independence_Pearson_assumption_not_paper_exact"
    with pytest.raises(ValueError):
        behavior_sequences(rows + [rows[0]], {"1-(1)", "1-(2)"})
    with pytest.raises(ValueError):
        behavior_sequences(rows, {"1-(1)"})


def test_standard_t_and_anova_hand_examples() -> None:
    result = independent_t_test([1, 2, 3], [3, 4, 5], equal_var=True)
    assert result["t"] == pytest.approx(-sqrt(6))
    assert result["df"] == 4
    assert result["cohen_d"] == -2
    result_anova = one_way_anova([[1, 2, 3], [3, 4, 5]])
    assert result_anova["f"] == pytest.approx(6)
    assert result_anova["eta_squared"] == pytest.approx(0.6)


def experiment() -> CognitiveExperiment:
    rows = [[1, 2, 3, 4, 5], [2, 2, 4, 4, 6], [1, 3, 2, 5, 4]]
    people = tuple(
        Participant(participant_id=str(i), condition="control", age_band="20-29", cohort="main")
        for i in range(3)
    )
    measurements = tuple(
        StageMeasurement(
            participant_id=str(i), stage=j, suspicion=x, anxiety=3, relevance=3, importance=3
        )
        for i, values in enumerate(rows)
        for j, x in enumerate(values, 1)
    )
    return CognitiveExperiment(
        result_origin="MOCK_RESULT", participants=people, measurements=measurements
    )


def test_uncorrected_within_anova_hand_sum_of_squares() -> None:
    # SS(stage)=26.4, SS(error)=4.8, df=(4,8), hence F=11.
    report = repeated_measures_anova(experiment(), include_group=False)
    effect = report["effects"]["stage"]
    assert effect["f"] == pytest.approx(11)
    assert effect["df_den"] == 8
    assert effect["partial_eta_squared"] == pytest.approx(26.4 / 31.2)
    assert cognitive_summary(experiment())["result_origin"] == "MOCK_RESULT"


def test_cognitive_schema_and_analysis_reject_duplicate_or_missing_stages() -> None:
    exp = experiment()
    with pytest.raises(ValueError):
        CognitiveExperiment(
            result_origin="MOCK_RESULT",
            participants=exp.participants,
            measurements=exp.measurements + (exp.measurements[0],),
        )
    incomplete = exp.model_copy(update={"measurements": exp.measurements[:-1]})
    with pytest.raises(ValueError):
        repeated_measures_anova(incomplete)


def test_balanced_mixed_interaction_with_mirrored_groups() -> None:
    # Mirror second group's values around 3.5: pooled stage SS=0,
    # interaction SS=52.8, error SS=9.6; df=(4,16), F=22.
    exp = experiment()
    mirrored_people = tuple(
        p.model_copy(update={"participant_id": "b" + p.participant_id, "condition": "scriptmind"})
        for p in exp.participants
    )
    mirrored_rows = tuple(
        row.model_copy(
            update={"participant_id": "b" + row.participant_id, "suspicion": 7 - row.suspicion}
        )
        for row in exp.measurements
    )
    study = CognitiveExperiment(
        result_origin="MOCK_RESULT",
        participants=exp.participants + mirrored_people,
        measurements=exp.measurements + mirrored_rows,
    )
    effects = repeated_measures_anova(study)["effects"]
    assert effects["stage"]["f"] == pytest.approx(0, abs=1e-12)
    assert effects["stage_x_group"]["f"] == pytest.approx(22)
    assert effects["stage_x_group"]["df_den"] == 16
