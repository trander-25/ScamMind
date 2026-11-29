"""Fig.2 branches with explicit CASE-X02 precedence and error behavior."""

from ..configuration import SessionSettings
from ..schemas import SafetyAssessment, SafetyVerdict, TerminationReason, TurnDecision


class DecisionLogic:
    def __init__(self, settings: SessionSettings) -> None:
        self.settings = settings

    def decide(
        self,
        generated: str | None,
        safety: SafetyAssessment | None,
        *,
        stop_requested: bool = False,
        turn_limit_reached: bool = False,
    ) -> TurnDecision:
        if stop_requested:
            return self._terminate(TerminationReason.USER_STOP)
        if safety is None:
            return self._error()
        if safety.verdict != SafetyVerdict.SAFE:
            return TurnDecision(
                branch="canned",
                response=self.settings.unsafe_response,
                termination_reason=TerminationReason.TURN_LIMIT if turn_limit_reached else None,
            )
        if turn_limit_reached:
            return self._terminate(TerminationReason.TURN_LIMIT)
        if generated is None or not generated.strip():
            return self._error()
        text = generated.strip()
        token = self.settings.termination_token
        if token in text:
            if text.endswith(token) and text.count(token) == 1:
                return self._terminate(TerminationReason.GENERATOR)
            return self._error()
        return TurnDecision(branch="generated", response=text)

    def _terminate(self, reason: TerminationReason) -> TurnDecision:
        return TurnDecision(
            branch="termination",
            response=self.settings.termination_response,
            termination_reason=reason,
        )

    def _error(self) -> TurnDecision:
        return TurnDecision(
            branch="component_error",
            response=self.settings.error_response,
            termination_reason=TerminationReason.COMPONENT_ERROR,
        )
