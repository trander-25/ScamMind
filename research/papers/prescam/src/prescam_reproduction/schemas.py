"""Native paper/source contracts and explicitly separate defensive extensions."""

from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from scammind_contracts import Conversation, EvidenceReference

Text = Annotated[str, StringConstraints(min_length=1, pattern=r"\S", strict=True)]
UnitScore = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False, strict=True)]


class ResearchModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class PsychologicalTechnique(StrEnum):
    AUTHORITY = "Authority"
    PHANTOM_RICHES = "Phantom Riches"
    FEAR = "Fear and Intimidation"
    LIKING = "Liking"
    URGENCY = "Urgency and Scarcity"
    PRETEXT = "Pretext and Trust"
    SOCIAL_NORMS = "Evoking Social Norms"
    CONSISTENCY = "Consistency"
    SOCIAL_PROOF = "Social Proof"


class ScamStage(StrEnum):
    INITIAL_CONTACT = "Initial Contact"
    ENGAGEMENT = "Engagement"
    TERMINATION = "Termination"


class ScamCategory(StrEnum):
    """Twenty names observed in the official demo, not a universal fraud taxonomy."""

    ADVANCE_FEE = "Advance Fee Loan"
    BANK_IMPOSTER = "Bank/Credit Card Company Imposter"
    COUNTERFEIT = "Counterfeit Product"
    CREDIT_CARDS = "Credit Cards"
    CRYPTO = "CryptoCurrency"
    DEBT = "Debt Collections"
    EMPLOYMENT = "Employment"
    INVOICE = "Fake Invoice/Supplier Bill"
    HOME = "Home Improvement"
    IDENTITY = "Identity Theft"
    INVESTMENT = "Investment"
    OTHER = "Other"
    PHISHING = "Phishing"
    RENTAL = "Rental"
    RETAIL = "Retail Business"
    ROMANCE = "Romance"
    LOTTERY = "Sweepstakes/Lottery/Prizes"
    TECH = "Tech Support"
    TRAVEL = "Travel/Vacation/Timeshare"
    SERVICE = "Worthless Problem-solving Service"


class KnowledgeStatus(StrEnum):
    OBSERVED = "observed"
    INFERRED = "inferred"
    UNKNOWN = "unknown"


class DataProvenance(ResearchModel):
    dataset_id: Text
    source_url: Text
    source_version: Text
    source_kind: Literal[
        "official_demo",
        "official_supplement",
        "official_dataset",
        "external_related",
        "independent",
        "synthetic_fixture",
        "benign",
    ]
    license: Text
    source_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    privacy_status: Literal[
        "unreviewed", "automatically_redacted", "reviewed_redacted", "synthetic_sanitized"
    ]
    privacy_review_id: Text | None = None
    usage_authorized: bool = False
    transformations: tuple[str, ...] = ()

    @model_validator(mode="after")
    def require_review(self) -> Self:
        if self.privacy_status == "reviewed_redacted" and self.privacy_review_id is None:
            raise ValueError("reviewed data needs a recorded human privacy review")
        if self.privacy_status == "synthetic_sanitized" and self.source_kind != "synthetic_fixture":
            raise ValueError("original data cannot be relabeled as a synthetic fixture")
        return self


class ScamReport(ResearchModel):
    report_id: Text
    narrative: Text = Field(repr=False)
    category: str | None = None
    interaction_hint: Literal["single_round", "insufficient_information"] | None = None
    provenance: DataProvenance


class PaperRound(ResearchModel):
    scammer_action: str | None
    scammer_action_verbatim: str | None = Field(repr=False)
    victim_action: str | None
    victim_action_verbatim: str | None = Field(repr=False)
    PTs: tuple[PsychologicalTechnique, ...]

    @model_validator(mode="after")
    def unique_techniques(self) -> Self:
        if len(set(self.PTs)) != len(self.PTs):
            raise ValueError("duplicate PT labels")
        return self


class PaperStructure(ResearchModel):
    """Appendix F output only; deterministic paper-profile validation is a separate step."""

    initial_contact: str | None
    engagement: tuple[PaperRound, ...]
    outcome: str | None


class NativeInstance(BaseModel):
    """Actual official demo schema; preserve unknown native metadata."""

    model_config = ConfigDict(extra="allow", hide_input_in_errors=True)
    scam_id: Text
    scam_type: ScamCategory
    description: Text = Field(repr=False)
    initial_contact: str | None
    engagement: tuple[PaperRound, ...]
    outcome: str | None
    num_engagement_rounds: int = Field(ge=0, strict=True)
    scammed: Literal[0, 1] | None
    scammed_reason: str | None

    @model_validator(mode="after")
    def validate_round_count(self) -> Self:
        if self.num_engagement_rounds != len(self.engagement):
            raise ValueError("native round count does not match engagement length")
        return self


class CompositeInstance(PaperStructure):
    """Task's composite representation; explicit mapping, not claimed native field names."""

    scam_category: ScamCategory | None
    original_narrative: str | None = Field(repr=False)
    scammed: Literal[0, 1] | None
    scammed_reason: str | None


class EvidenceSpan(ResearchModel):
    reference: EvidenceReference
    quote: Text = Field(repr=False)
    status: Literal["observed"] = "observed"


class PTAction(ResearchModel):
    summary: Text
    techniques: tuple[PsychologicalTechnique, ...]
    evidence: EvidenceSpan
    status: Literal["inferred"] = "inferred"


class VictimResponse(ResearchModel):
    summary: Text
    evidence: EvidenceSpan | None = None
    status: Literal["inferred", "unknown"] = "inferred"


class EngagementRound(ResearchModel):
    position: int = Field(ge=1, strict=True)
    scammer: PTAction
    victim: VictimResponse | None


class ScamOutcome(ResearchModel):
    summary: str | None
    scammed: Literal[0, 1] | None = None
    reason: str | None = None
    status: KnowledgeStatus = KnowledgeStatus.UNKNOWN


class ScamKillChain(ResearchModel):
    schema_version: Literal["prescam-defensive-0.1"] = "prescam-defensive-0.1"
    report_id: Text
    scam_category: str | None = None
    initial_contact: str | None
    engagement: tuple[EngagementRound, ...]
    termination: ScamOutcome
    provenance: DataProvenance

    @model_validator(mode="after")
    def validate_order(self) -> Self:
        if [r.position for r in self.engagement] != list(range(1, len(self.engagement) + 1)):
            raise ValueError("engagement positions must be consecutive and chronological")
        return self


class VerificationIssue(ResearchModel):
    code: Text
    round_position: int | None = None


class VerificationReport(ResearchModel):
    valid: bool
    issues: tuple[VerificationIssue, ...]
    semantic_correctness: Literal["not_verified"] = "not_verified"


class ReflectionAudit(ResearchModel):
    before_sha256: Text
    after_sha256: Text
    changed_fields: tuple[str, ...]
    before_validation: VerificationReport
    after_validation: VerificationReport
    selection: Literal["reviewed", "original_retained", "rejected"]
    improvement: Literal["not_established"] = "not_established"


class PipelineResult(ResearchModel):
    result_origin: Literal["MOCK_RESULT", "authorized_processing"]
    status: Literal[
        "accepted", "single_round", "not_multi_round", "insufficient_information", "invalid_output"
    ]
    structure: PaperStructure | None = None
    chain: ScamKillChain | None = None
    audit: ReflectionAudit | None = None
    error_type: str | None = None


class ObservedPrefix(ResearchModel):
    report_id: Text
    round_index: int = Field(ge=0, strict=True)
    conversation: Conversation


class PrefixExample(ResearchModel):
    scam_id: Text
    round_index: int = Field(ge=1, strict=True)
    total_rounds: int = Field(ge=2, strict=True)
    label_binary: Literal[0, 1]
    text: Text = Field(repr=False)

    @model_validator(mode="after")
    def validate_prefix(self) -> Self:
        if self.round_index >= self.total_rounds:
            raise ValueError("prefix must exclude the final engagement round")
        return self


class ScoredPrefix(ResearchModel):
    example: PrefixExample
    score: UnitScore | None


class TerminationPrediction(ResearchModel):
    report_id: Text
    score: UnitScore | None
    status: Literal["predicted", "insufficient_context", "invalid_output", "unavailable"]
    model_id: Text
    evidence: tuple[EvidenceReference, ...] = ()
    interpretation: Literal["termination_proximity_not_scam_or_loss_probability"] = (
        "termination_proximity_not_scam_or_loss_probability"
    )

    @model_validator(mode="after")
    def match_score_status(self) -> Self:
        if (self.status == "predicted") != (self.score is not None):
            raise ValueError("only predicted status may carry a score")
        return self


class BoundaryResult(ResearchModel):
    status: Literal["selected", "insufficient_evidence", "insufficient_context"]
    round_index: int | None
    context_confidence: UnitScore | None
    threshold: UnitScore

    @model_validator(mode="after")
    def validate_selected(self) -> Self:
        if self.status == "selected":
            if self.round_index is None or self.round_index < 1 or self.context_confidence is None:
                raise ValueError("selected boundary needs a positive index and confidence")
            if self.context_confidence < self.threshold:
                raise ValueError("selected boundary must meet threshold")
        elif self.round_index is not None:
            raise ValueError("unselected boundary cannot carry an index")
        return self


class RiskHypothesis(ResearchModel):
    category: Literal[
        "identity_verification", "payment_verification", "data_disclosure", "pressure", "unknown"
    ]
    techniques: tuple[PsychologicalTechnique, ...]
    evidence: tuple[EvidenceReference, ...]
    uncertainty: Literal["hypothesis_requires_verification"] = "hypothesis_requires_verification"


class DefensiveForecast(ResearchModel):
    status: Literal["hypotheses_only", "unknown", "insufficient_context"]
    hypotheses: tuple[RiskHypothesis, ...]
    recommendations: tuple[
        Literal["verify_via_independent_channel", "pause_and_review", "request_context"], ...
    ]
    verification_required: Literal[True] = True
    methodology: Literal["defensive_adaptation_not_original_action_generation"] = (
        "defensive_adaptation_not_original_action_generation"
    )
