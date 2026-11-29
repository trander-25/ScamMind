"""Paper/native/adapter contracts kept distinct; no product risk schema is asserted."""

from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, JsonValue, StringConstraints, model_validator
from scammind_contracts import Conversation, EvidenceReference

Text = Annotated[str, StringConstraints(min_length=1, pattern=r"\S", strict=True)]


class ResearchModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid", frozen=True, validate_default=True, hide_input_in_errors=True
    )


class Label(StrEnum):
    SCAM = "scam"
    NON_SCAM = "non_scam"


class NativeOutput(BaseModel):
    """ORIGINAL_CODE shape: preserve label spelling and additional raw fields."""

    model_config = ConfigDict(extra="allow", hide_input_in_errors=True)
    label: Text
    next_utterance: str | None = Field(default=None, repr=False)
    rationale: str | None = None


class NativeSample(BaseModel):
    model_config = ConfigDict(extra="allow", hide_input_in_errors=True)
    conversation: Text = Field(repr=False)
    output: NativeOutput
    case: str | int | None = None
    source: str | None = None
    vishing: str | None = None


class LawOrderSample(BaseModel):
    """Actual related public samples, not the unavailable CSID instruction format."""

    model_config = ConfigDict(extra="allow", hide_input_in_errors=True)
    conversation: Text = Field(repr=False)
    output: str | None = Field(default=None, repr=False)
    intention: tuple[str, ...] | None = None
    case: str | None = None
    file: str | None = None
    time: str | None = None
    source: str | None = None

    @model_validator(mode="after")
    def require_original_target(self) -> Self:
        if self.output is None and self.intention is None:
            raise ValueError("related sample needs output or intention annotation")
        return self


class GroundTruth(ResearchModel):
    label: Label
    next_utterance: str | None = Field(default=None, repr=False)
    rationale: str | None = None

    @model_validator(mode="after")
    def validate_scam_reference(self) -> Self:
        if self.label == Label.SCAM and (
            not self.next_utterance
            or not self.next_utterance.strip()
            or not self.rationale
            or not self.rationale.strip()
        ):
            raise ValueError("scam ground truth requires next_utterance and rationale")
        return self


class InstructionSample(ResearchModel):
    sample_id: Text
    case_id: Text | None = None
    split: Literal["train", "dev", "test", "fixture"]
    conversation: Text = Field(repr=False)
    ground_truth: GroundTruth
    origin: Literal["original_dataset", "synthetic_fixture"]


class Prediction(ResearchModel):
    label: Label
    next_utterance: str | None = Field(default=None, repr=False)
    rationale: str | None = None

    @model_validator(mode="after")
    def validate_table_eight(self) -> Self:
        if self.label == Label.SCAM:
            if not self.next_utterance or not self.next_utterance.strip():
                raise ValueError("scam prediction requires next_utterance")
            if not self.rationale or not self.rationale.strip():
                raise ValueError("scam prediction requires rationale")
        elif self.next_utterance is not None or self.rationale is not None:
            raise ValueError("Table 8 non_scam prediction contains only label")
        return self


class ParseOutcome(ResearchModel):
    raw_text: str = Field(repr=False, exclude=True)
    parsed: dict[str, JsonValue] | None = None
    prediction: Prediction | None = None
    error: Literal["invalid_json", "invalid_schema", "unknown_label"] | None = None
    transformations: tuple[str, ...] = ()

    @model_validator(mode="after")
    def validate_outcome(self) -> Self:
        if (self.prediction is None) == (self.error is None):
            raise ValueError("exactly one of prediction or error is required")
        return self


class TaskInput(ResearchModel):
    conversation: Conversation
    scenario: Text | None = None

    @model_validator(mode="after")
    def require_context(self) -> Self:
        if not self.conversation.messages:
            raise ValueError("CSIT requires context; missing context is not a non-scam prediction")
        return self


class DefensiveAssessment(ResearchModel):
    """ADAPTER: review context, never expose generated scammer dialogue or approve payment."""

    research_label: Label
    interpretation: str | None
    reviewed_context: tuple[EvidenceReference, ...]
    verification_required: Literal[True] = True
    payment_authorization: Literal["not_provided"] = "not_provided"


class AnnotatedUtterance(ResearchModel):
    case_id: Text
    position: int = Field(ge=0, strict=True)
    speaker: Literal["scammer"]
    utterance: Text = Field(repr=False)
    scenario_id: int = Field(ge=1, le=5, strict=True)
    intent_id: Text
    taxonomy_version: Literal["appendix_e5"] = "appendix_e5"


class JudgeInput(ResearchModel):
    sample_id: Text
    field: Literal["next_utterance", "rationale"]
    reference: Text = Field(repr=False)
    candidate: Text = Field(repr=False)


class JudgeScore(ResearchModel):
    sample_id: Text
    field: Literal["next_utterance", "rationale"]
    score: float = Field(ge=0, le=1, allow_inf_nan=False, strict=True)
    origin: Literal["MOCK_RESULT", "saved_judge_result"]


class HumanRating(ResearchModel):
    sample_id: Text
    rater_id: Text
    field: Literal["next_utterance", "rationale"]
    score: int = Field(ge=1, le=7, strict=True)


class Participant(ResearchModel):
    participant_id: Text
    condition: Literal["control", "single_warning", "scriptmind"]
    age_band: Literal["20-29", "30-39", "40-49", "50-59"]
    cohort: Literal["main", "preliminary"]


class CognitiveProtocol(ResearchModel):
    provenance: Literal["ORIGINAL_PAPER"]
    source: Text
    status: Literal["DOCUMENTED_ONLY_NO_PARTICIPANT_DATA"]
    recruited: int = Field(gt=0)
    main_participants: int = Field(gt=0)
    preliminary_participants: int = Field(ge=0)
    main_per_group: int = Field(gt=0)
    groups: tuple[Literal["control", "single_warning", "scriptmind"], ...]
    age_bands: tuple[Literal["20-29", "30-39", "40-49", "50-59"], ...]
    assignment: Text
    stages: Literal[5]
    utterances: int = Field(gt=0)
    utterances_per_stage_range: tuple[int, int]
    likert_range: tuple[Literal[1], Literal[7]]
    variables: tuple[Literal["suspicion", "anxiety", "relevance", "importance"], ...]
    single_warning_stage: int = Field(ge=1, le=5)
    scriptmind_stimuli: Text
    analysis: tuple[Text, ...]
    reported_correction: Text
    reported_software: Text
    significance_level: float = Field(gt=0, lt=1)
    bootstrap_parameters: dict[str, JsonValue] | None
    randomization_seed: int | None
    raw_participant_measurements: str | None
    irb: Text
    recruitment_dates: tuple[Text, Text]
    notes: Text

    @model_validator(mode="after")
    def validate_design(self) -> Self:
        if len(set(self.groups)) != 3 or len(self.groups) != 3:
            raise ValueError("three distinct conditions required")
        if self.main_participants != self.main_per_group * len(self.groups):
            raise ValueError("main cohort must match group allocation")
        if self.recruited != self.main_participants + self.preliminary_participants:
            raise ValueError("recruited count must equal both cohorts")
        lo, hi = self.utterances_per_stage_range
        if not 0 < lo <= hi or not lo * self.stages <= self.utterances <= hi * self.stages:
            raise ValueError("invalid stage utterance range")
        return self


class StageMeasurement(ResearchModel):
    participant_id: Text
    stage: int = Field(ge=1, le=5, strict=True)
    suspicion: int = Field(ge=1, le=7, strict=True)
    anxiety: int = Field(ge=1, le=7, strict=True)
    relevance: int = Field(ge=1, le=7, strict=True)
    importance: int = Field(ge=1, le=7, strict=True)


class CognitiveExperiment(ResearchModel):
    result_origin: Literal["MOCK_RESULT", "authorized_measurement"]
    participants: tuple[Participant, ...]
    measurements: tuple[StageMeasurement, ...]

    @model_validator(mode="after")
    def validate_participants_and_stages(self) -> Self:
        ids = {p.participant_id for p in self.participants}
        if len(ids) != len(self.participants):
            raise ValueError("duplicate participant_id")
        keys: set[tuple[str, int]] = set()
        for row in self.measurements:
            key = (row.participant_id, row.stage)
            if row.participant_id not in ids or key in keys:
                raise ValueError("unknown participant or duplicate stage measurement")
            keys.add(key)
        return self


class ResearchReport(ResearchModel):
    result_origin: Literal["MOCK_RESULT", "saved_prediction_evaluation"]
    classification: dict[str, JsonValue]
    judge_summary: dict[str, JsonValue]
    defensive_assessment: DefensiveAssessment | None = None
    interpretation: Literal["structural_verification_not_research_performance"]
