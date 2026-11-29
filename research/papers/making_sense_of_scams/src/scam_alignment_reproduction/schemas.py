"""EXTENSION typed contracts; the paper does not publish a machine-readable schema."""

from typing import Any, Literal, Self

from pydantic import AwareDatetime, ConfigDict, Field, field_validator, model_validator
from scammind_contracts.base import Contract, Identifier

Speaker = Literal["A", "B"]
Level = Literal["lexical", "syntactic", "semantic", "situation"]
LEVELS: tuple[Level, ...] = ("lexical", "syntactic", "semantic", "situation")
Context = Literal["FULL", "PARTIAL", "NONE"]


class Record(Contract):
    model_config = ConfigDict(allow_inf_nan=False, hide_input_in_errors=True)


class Message(Record):
    message_id: Identifier
    speaker: Speaker
    text: str = Field(min_length=1)
    timestamp_raw: str | None = None
    timestamp_parsed: AwareDatetime | None = None
    source_ids: tuple[Identifier, ...] = ()

    @field_validator("text")
    @classmethod
    def nonblank(cls, text: str) -> str:
        if not text.strip():
            raise ValueError("blank message")
        return text


class Conversation(Record):
    conversation_id: Identifier
    messages: tuple[Message, ...] = ()
    source_sha256: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    context: Context = "PARTIAL"

    @model_validator(mode="after")
    def unique_ids(self) -> Self:
        ids = [item.message_id for item in self.messages]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate message IDs")
        if self.context == "NONE" and self.messages:
            raise ValueError("NONE context cannot contain observed messages")
        return self


class DialogueRound(Record):
    conversation_id: Identifier
    round_index: int = Field(ge=1, strict=True)
    a: Message
    b: Message

    @model_validator(mode="after")
    def ordered_pair(self) -> Self:
        if self.a.speaker != "A" or self.b.speaker != "B":
            raise ValueError("round must be ordered A then B")
        if self.a.message_id == self.b.message_id:
            raise ValueError("round requires two distinct messages")
        return self


class FinancialRequestAnnotation(Record):
    conversation_id: Identifier
    source_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    annotator_id: Identifier
    status: Literal["verified_financial_request", "no_request", "nonfinancial_only", "uncertain"]
    request_message_id: Identifier | None = None
    requesting_speaker: Speaker | None = None
    notes: str = ""
    provenance: Literal["EXTENSION"] = "EXTENSION"

    @model_validator(mode="after")
    def required_boundary(self) -> Self:
        verified = self.status == "verified_financial_request"
        if verified != (
            self.request_message_id is not None and self.requesting_speaker is not None
        ):
            raise ValueError("verified annotation requires boundary ID and requesting speaker")
        if not verified and (self.request_message_id or self.requesting_speaker):
            raise ValueError("unverified annotation cannot supply a financial boundary")
        return self


class AlignmentScore(Record):
    round_index: int = Field(ge=1, strict=True)
    value: float | None = Field(default=None, ge=-1, le=1)
    evidence_ids: tuple[Identifier, ...]
    undefined_reason: str | None = None

    @model_validator(mode="after")
    def explain_missing(self) -> Self:
        if (self.value is None) != (self.undefined_reason is not None):
            raise ValueError("undefined value must have a reason, defined value must not")
        return self


class AlignmentTrajectory(Record):
    level: Level
    scores: tuple[AlignmentScore, ...] = ()

    @model_validator(mode="after")
    def ordered_scores(self) -> Self:
        if [s.round_index for s in self.scores] != list(range(1, len(self.scores) + 1)):
            raise ValueError("trajectory rounds must start at 1 and be contiguous")
        if self.level in ("lexical", "syntactic") and any(
            s.value is not None and s.value < 0 for s in self.scores
        ):
            raise ValueError("Jaccard values must be nonnegative")
        return self


class DiscourseState(Record):
    conversation_id: Identifier
    round_index: int = Field(ge=0, strict=True)
    alpha: float = Field(ge=0, le=1)
    a: tuple[float, ...]
    b: tuple[float, ...]


class WindowSummary(Record):
    level: Level
    start_round: int = Field(ge=1)
    end_round: int = Field(ge=1)
    observed_points: int = Field(ge=0)
    mean: float | None
    slope: float | None
    spearman: float | None


class AlignmentPattern(Record):
    pattern_id: Literal["stable_surface_declining_meaning"]
    start_round: int
    end_round: int
    evidence_ids: tuple[Identifier, ...]
    provenance: Literal["EXTENSION"] = "EXTENSION"
    limitation: str = "Descriptive heuristic; unvalidated as a scam detector."


class SensemakingHint(Record):
    condition: int = Field(ge=0, le=4, strict=True)
    displayed_levels: tuple[Level, ...] = ()
    recent_scores: dict[Level, tuple[AlignmentScore, ...]] = Field(default_factory=dict)
    summaries: tuple[WindowSummary, ...] = ()
    patterns: tuple[AlignmentPattern, ...] = ()
    keyword_matches: tuple[str, ...] = ()
    evidence_ids: tuple[Identifier, ...] = ()
    text: str
    context: Context
    limitations: tuple[str, ...]
    provenance: Literal["EXTENSION"] = "EXTENSION"


class AnalysisConfig(Record):
    config_id: Identifier
    alpha: float = Field(ge=0, le=1)
    tokenizer_id: Identifier
    parser_id: Identifier
    encoder_id: Identifier
    stopwords: tuple[str, ...] = ()
    recent_rounds: int = Field(default=5, ge=2, strict=True)
    low_slope_tolerance: float = Field(default=0.02, ge=0)
    high_decline_threshold: float = Field(default=0.02, gt=0)
    keywords: tuple[str, ...] = ()
    boundary_round_policy: Literal["reject", "drop_unpaired_edges"] = "reject"
    provenance: Literal["EXTENSION"] = "EXTENSION"


class AnalysisResult(Record):
    conversation_id: Identifier
    observation_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    context: Context
    analyzed_rounds: int = Field(ge=0)
    trajectories: tuple[AlignmentTrajectory, ...]
    recent_summaries: tuple[WindowSummary, ...]
    patterns: tuple[AlignmentPattern, ...]
    evidence_ids: tuple[Identifier, ...]
    missing_information: tuple[str, ...]
    configuration: AnalysisConfig
    limitations: tuple[str, ...]
    resource_provenance: tuple[str, ...]

    @model_validator(mode="after")
    def four_consistent_levels(self) -> Self:
        if tuple(t.level for t in self.trajectories) != LEVELS:
            raise ValueError("exactly four ordered trajectories are required")
        if any(len(t.scores) != self.analyzed_rounds for t in self.trajectories):
            raise ValueError("trajectory lengths differ from analyzed_rounds")
        if self.context == "NONE" and self.analyzed_rounds:
            raise ValueError("NONE cannot have observed rounds")
        return self


class DatasetMetadata(Record):
    dataset_id: Identifier
    version: Identifier
    source_url: str
    license: str
    sha256_by_file: dict[str, str]
    native_file_count: int = Field(ge=0)
    transformations: tuple[str, ...] = ()
    provenance: str


class ExperimentResult(Record):
    run_id: Identifier
    result_kind: Literal["synthetic_verification", "experimental"]
    experiment: Literal["experiment_1", "experiment_2", "ablation"]
    executed_at: str
    source_id: str
    source_sha256: str
    dataset_hashes: dict[str, str]
    configuration: dict[str, Any]
    config_sha256: str
    model_identifiers: dict[str, str]
    environment: dict[str, Any]
    metrics: dict[str, Any]
    limitations: tuple[str, ...]


class ConfidenceRating(Record):
    round_index: int = Field(ge=1, le=20, strict=True)
    rating: int = Field(ge=1, le=10, strict=True)


class StudyTrial(Record):
    participant_id: Identifier
    dialogue_id: Identifier
    condition: int = Field(ge=0, le=4, strict=True)
    truth_scam: bool = Field(strict=True)
    judged_scam: bool = Field(strict=True)
    final_round: int = Field(ge=1, le=20, strict=True)
    confidence: tuple[ConfidenceRating, ...]

    @model_validator(mode="after")
    def observed_ratings(self) -> Self:
        if [r.round_index for r in self.confidence] != list(range(1, self.final_round + 1)):
            raise ValueError("require one rating per exposed round, no future/imputed rounds")
        return self
