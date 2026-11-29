"""EXTENSION: hypotheses from observed PTs only, never future scam-action generation."""

from collections.abc import Sequence

from .schemas import DefensiveForecast, EngagementRound, RiskHypothesis
from .schemas import PsychologicalTechnique as PT


def defensive_forecast(
    observed_rounds: Sequence[EngagementRound], *, context_present: bool
) -> DefensiveForecast:
    if not context_present:
        return DefensiveForecast(
            status="insufficient_context", hypotheses=(), recommendations=("request_context",)
        )
    hypotheses: list[RiskHypothesis] = []
    for row in observed_rounds:
        techniques = row.scammer.techniques
        category = "unknown"
        if PT.AUTHORITY in techniques or PT.PRETEXT in techniques:
            category = "identity_verification"
        elif PT.PHANTOM_RICHES in techniques:
            category = "payment_verification"
        elif PT.FEAR in techniques or PT.URGENCY in techniques:
            category = "pressure"
        if category != "unknown":
            hypotheses.append(
                RiskHypothesis.model_validate(
                    {
                        "category": category,
                        "techniques": techniques,
                        "evidence": (row.scammer.evidence.reference,),
                    }
                )
            )
    return DefensiveForecast(
        status="hypotheses_only" if hypotheses else "unknown",
        hypotheses=tuple(hypotheses),
        recommendations=("verify_via_independent_channel", "pause_and_review")
        if hypotheses
        else ("request_context",),
    )
