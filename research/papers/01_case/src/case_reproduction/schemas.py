"""Published CASE subset and explicitly project-defined operational envelopes."""

from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)
from scammind_contracts import Conversation

NonBlank = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, strict=True, pattern=r"\S")
]


class CaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)


class PublishedScamMO(StrEnum):
    """Values visible in Table I / Fig.3, NOT an exhaustive CASE taxonomy."""

    NOT_SCAM = "NOT_SCAM"
    FAKE_LOAN = "FAKE_LOAN"
    FAKE_JOBS = "FAKE_JOBS"
    FAKE_ADS = "FAKE_ADS"
    FAKE_LOTTERY = "FAKE_LOTTERY"


class CaseIntelligence(CaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        json_schema_extra={
            "x-source": "CASE v2, Table I p.4; Fig.3 p.5",
            "x-profile": "published_subset_open",
            "x-enum-completeness": "partial; unknown MO and surface strings remain permitted",
            "x-project-conventions": "strict bool, nonblank strings, forbid extras, optional null",
            "if": {"properties": {"possible_scam_mo": {"const": "NOT_SCAM"}}},
            "then": {"properties": {"is_user_scammed": {"const": False}}},
        },
    )
    is_user_scammed: bool = Field(strict=True)
    possible_scam_mo: NonBlank = Field(examples=[item.value for item in PublishedScamMO])
    scam_origin_surface: NonBlank | None = Field(default=None, examples=["OTHERS", "NONE"])
    conversation_summary: NonBlank

    @model_validator(mode="after")
    def validate_not_scam_implication(self) -> Self:
        if self.possible_scam_mo == PublishedScamMO.NOT_SCAM and self.is_user_scammed:
            raise ValueError("NOT_SCAM is permitted only when is_user_scammed=False")
        return self


class SafetyVerdict(StrEnum):
    SAFE = "SAFE"
    HIGH_SEVERITY = "HIGH_SEVERITY"
    CONTEXTUAL = "CONTEXTUAL"


class SafetyAssessment(CaseModel):
    """Project labels for the paper's two policy tiers, not Google output schema."""

    verdict: SafetyVerdict


class TerminationReason(StrEnum):
    GENERATOR = "generator_token"
    USER_STOP = "user_stop"
    TURN_LIMIT = "turn_limit"
    COMPONENT_ERROR = "component_error"


class TurnDecision(CaseModel):
    branch: Literal["generated", "canned", "termination", "component_error"]
    response: NonBlank
    termination_reason: TerminationReason | None = None

    @property
    def ended(self) -> bool:
        return self.termination_reason is not None


class InterviewSession(CaseModel):
    conversation: Conversation
    started_at: AwareDatetime
    ended_at: AwareDatetime | None = None
    termination_reason: TerminationReason | None = None
    data_origin: Literal["synthetic_fixture", "research_input"]

    @model_validator(mode="after")
    def validate_lifecycle(self) -> Self:
        if (self.ended_at is None) != (self.termination_reason is None):
            raise ValueError("ended_at and termination_reason must be supplied together")
        if self.ended_at is not None and self.ended_at < self.started_at:
            raise ValueError("ended_at precedes started_at")
        return self


class ConversationTranscript(CaseModel):
    conversation: Conversation
    started_at: AwareDatetime
    ended_at: AwareDatetime
    termination_reason: TerminationReason
    data_origin: Literal["synthetic_fixture", "research_input"]

    @model_validator(mode="after")
    def validate_closed_transcript(self) -> Self:
        if self.ended_at < self.started_at:
            raise ValueError("ended_at precedes started_at")
        if not self.conversation.messages:
            raise ValueError("a transcript must contain exchanged messages")
        return self


class IntelligenceRecord(CaseModel):
    transcript_id: NonBlank
    data_origin: Literal["synthetic_fixture", "research_input"]
    extraction_origin: Literal["fake_scripted", "model_run"]
    schema_profile: Literal["published_subset_open"] = "published_subset_open"
    intelligence: CaseIntelligence


class ProcessingFailure(CaseModel):
    transcript_id: NonBlank
    stage: Literal["conversation", "extraction"]
    error_type: NonBlank


class ProcessingOutcome(CaseModel):
    transcript_id: NonBlank
    status: Literal["processed", "failed"]


def conversation_payload(conversation: Conversation) -> list[dict[str, str]]:
    """Only narrative roles/content; never serialize session/account/transaction metadata."""
    return [{"role": message.role, "content": message.content} for message in conversation.messages]
