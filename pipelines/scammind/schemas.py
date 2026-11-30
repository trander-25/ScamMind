from typing import Annotated, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


def identifier() -> str:
    return str(uuid4())


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Transaction(Contract):
    amount: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    currency: str = Field(default="VND", max_length=8)
    recipient_status: Literal["unknown", "known", "reported"] = "unknown"
    purpose: str = Field(default="", max_length=2000)
    new_recipient: bool = True
    behavioral_anomaly: bool = False
    mandatory_warning: bool = False


class PartnerContext(Contract):
    """Authoritative only when attached by a server-side authenticated adapter."""

    source: Literal["mock_partner", "authenticated_partner"]
    reference: str = Field(min_length=1, max_length=100)
    payment_status: Literal["allowed", "warning", "blocked"] = "allowed"
    mandatory_control: Literal["none", "verify_with_partner"] = "none"
    warning_message: str = Field(default="", max_length=500)
    screening_requested: bool = False


class SessionInput(Contract):
    mode: Literal["personal", "sandbox", "partner"] = "personal"
    trigger: Literal["user_triggered", "risk_triggered", "preventive"] = "user_triggered"
    consent: bool
    partner_consent: bool = False
    transaction: Transaction = Field(default_factory=Transaction)
    partner_context: PartnerContext | None = None


class TurnInput(Contract):
    revision: int = Field(ge=0)
    request_id: str = Field(min_length=8, max_length=100, pattern=r"^[\w-]+$")
    text: str = Field(default="", max_length=64000)
    external_conversation: str = Field(default="", max_length=64000)
    end_session: bool = False
    decline: bool = False
    language: Literal["vi", "en"] | None = None


class AnalyzeInput(TurnInput):
    consent: bool


class Evidence(Contract):
    evidence_id: str = Field(default_factory=identifier)
    source_type: Literal["user_reported", "external_conversation", "partner_provided"]
    source_reference: str
    content: str
    verification: Literal["unverified"] = "unverified"
    limitations: str = "Thông tin được cung cấp chưa được xác minh độc lập."


class Finding(Contract):
    type: str = Field(max_length=100)
    evidence_id: str
    excerpt: str = Field(min_length=1, max_length=1000)


class CognitiveContext(Contract):
    """Stated circumstances with source spans, never a psychological diagnosis."""

    payment_purpose: list[Finding] = Field(default_factory=list, max_length=2)
    requester_relationship: list[Finding] = Field(default_factory=list, max_length=2)
    trust_basis: list[Finding] = Field(default_factory=list, max_length=2)
    expected_benefit: list[Finding] = Field(default_factory=list, max_length=2)
    time_pressure: list[Finding] = Field(default_factory=list, max_length=2)
    threat: list[Finding] = Field(default_factory=list, max_length=2)
    secrecy_request: list[Finding] = Field(default_factory=list, max_length=2)
    verification_status: list[Finding] = Field(default_factory=list, max_length=2)
    unresolved_assumptions: list[str] = Field(default_factory=list, max_length=3)

    def findings(self) -> list[Finding]:
        return [
            item
            for name in type(self).model_fields
            if name != "unresolved_assumptions"
            for item in getattr(self, name)
        ]


class Intelligence(Contract):
    suspected_categories: list[str] = Field(default_factory=list, max_length=6)
    observed_facts: list[Finding] = Field(default_factory=list, max_length=12)
    risk_signals: list[Finding] = Field(default_factory=list, max_length=12)
    manipulation_hypotheses: list[Finding] = Field(default_factory=list, max_length=8)
    benign_explanations: list[str] = Field(default_factory=list, max_length=6)
    conflicting_facts: list[str] = Field(default_factory=list, max_length=6)
    missing_information: list[str] = Field(default_factory=list, max_length=6)
    purpose_known: bool = False
    sufficient_context: bool = False
    crime_script_status: Literal["insufficient_context", "hypothesis", "not_applicable"]
    crime_script_hypothesis: str = Field(default="", max_length=1500)
    progression_status: Literal["insufficient_context", "hypothesis", "not_applicable"]
    progression_hypothesis: str = Field(default="", max_length=1500)
    qualitative_conversation_assessment: str = Field(default="", max_length=1500)
    evidence_strength: Literal["limited", "moderate", "strong"] = "limited"
    uncertainty: Literal["high", "moderate", "low"] = "high"
    cognitive_context: CognitiveContext | None = None
    clarification_needed: bool = False
    clarification_reason: str = Field(default="", max_length=500)
    context_coverage: (
        dict[Literal["purpose", "request", "requester", "circumstances"], list[Finding]] | None
    ) = None


class Defense(Contract):
    message: str = Field(min_length=1, max_length=2500)
    quick_replies: list[str] = Field(default_factory=list, max_length=4)
    question_key: str = Field(default="", max_length=120)
    referenced_evidence_ids: list[str] = Field(default_factory=list, max_length=12)
    verification_checklist: list[str] = Field(default_factory=list, max_length=5)
    optional_evidence_reason: str = Field(default="", max_length=500)
    suggested_questions: list[Annotated[str, Field(min_length=1, max_length=160)]] = Field(
        default_factory=list, max_length=3
    )


class JointTurn(Defense):
    """One inference, two logical outputs; deterministic policy stays outside the model."""

    intelligence: Intelligence


class Decision(Contract):
    policy_version: str = "2.0"
    risk_level: Literal["unknown", "low", "elevated", "high"]
    assessment_status: str
    action: str
    terminal: bool = False
    summary: str
    intervention_required: bool = False
    intervention_strategy: Literal[
        "context_acquisition",
        "evidence_explanation",
        "active_reflection",
        "consider_the_opposite",
        "perspective_taking",
        "cognitive_pause",
        "independent_verification",
        "actionable_defense",
        "abstention",
        "human_escalation",
    ] = "abstention"


class State(Contract):
    session_id: str = Field(default_factory=identifier)
    revision: int = 0
    processing: bool = False
    status: Literal["active", "completed"] = "active"
    input: SessionInput
    context_level: Literal["LIMITED_CONTEXT", "PARTIAL_CONTEXT", "FULL_CONTEXT"] = "LIMITED_CONTEXT"
    evidence: list[Evidence] = Field(default_factory=list)
    messages: list[dict[str, str]] = Field(default_factory=list)
    questions_asked: list[str] = Field(default_factory=list)
    intelligence: Intelligence | None = None
    decision: Decision | None = None
    response: Defense | None = None
    timeline: list[dict[str, str | int | float]] = Field(default_factory=list)
    outcome: str | None = None
    operational_metrics: dict[str, int | float | str] = Field(default_factory=dict)
