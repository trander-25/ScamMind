import pytest
from case_reproduction.composition import OfflineRuntime
from case_reproduction.conversational_agent import DecisionLogic
from case_reproduction.schemas import SafetyAssessment, SafetyVerdict, TerminationReason


@pytest.mark.parametrize(
    ("generated", "verdict", "branch", "ended"),
    [
        ("A question?", SafetyVerdict.SAFE, "generated", False),
        ("<CASE_END>", SafetyVerdict.HIGH_SEVERITY, "canned", False),
        ("Unrelated advice", SafetyVerdict.CONTEXTUAL, "canned", False),
        ("<CASE_END>", SafetyVerdict.SAFE, "termination", True),
        ("Question?", None, "component_error", True),
        (" ", SafetyVerdict.SAFE, "component_error", True),
        (None, SafetyVerdict.SAFE, "component_error", True),
        ("<CASE_END> text afterwards", SafetyVerdict.SAFE, "component_error", True),
    ],
)
def test_figure_two_branches_and_project_failure_policy(
    runtime: OfflineRuntime,
    generated: str | None,
    verdict: SafetyVerdict | None,
    branch: str,
    ended: bool,
) -> None:
    safety = SafetyAssessment(verdict=verdict) if verdict is not None else None
    decision = DecisionLogic(runtime.configuration.session).decide(generated, safety)
    assert decision.branch == branch
    assert decision.ended is ended
    assert "<CASE_END>" not in decision.response
    if branch == "canned":
        assert decision.response == runtime.configuration.session.unsafe_response


def test_explicit_stop_and_turn_limit(runtime: OfflineRuntime) -> None:
    logic = DecisionLogic(runtime.configuration.session)
    assert (
        logic.decide(None, None, stop_requested=True).termination_reason
        == TerminationReason.USER_STOP
    )
    assert (
        logic.decide(
            "Question?", SafetyAssessment(verdict=SafetyVerdict.SAFE), turn_limit_reached=True
        ).termination_reason
        == TerminationReason.TURN_LIMIT
    )
