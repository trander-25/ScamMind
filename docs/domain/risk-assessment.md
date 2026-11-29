# Risk assessment, evidence and uncertainty

Source edition and locator keys: [source map](README.md#source-map). These are domain inputs
and proposed contracts, not a deployed scoring model or a validated psychological instrument.

## Risk inputs explicitly discussed by the briefing

| Input/view | Source support | Interpretation limit |
| --- | --- | --- |
| Transaction risk | [SOURCE] Assess scam risk before execution and alert the user; AI/ML are suggested tools (MEASURES p.5) | No feature list, model, target definition, scoring formula, threshold or calibration is published |
| Payee risk | [SOURCE] Use available information about the recipient account; EN13 mentions Zelle Risk Insights (MEASURES p.5; EN13 p.8) | Availability is conditional; a suspected/reported account is not a proven criminal account |
| Behavioral biometrics | [SOURCE] Interaction patterns may indicate unauthorized access; also discussed for anomalies associated with being scammed (MEASURES pp.4-5) | Not a reliable standalone measure of deception, psychological state, disability, or intent |
| Shared scam intelligence | [SOURCE] Reports/suspicions about accounts can inform alerts, analysis and model development (MEASURES p.6) | Report status, reliability, recency, duplication and sharing permission remain relevant; the briefing supplies no scoring protocol |
| System-level analysis | [SOURCE] Operator-wide flows can improve visibility; some operators combine other rails; MITS is an external example (MEASURES p.6) | No automatic access for ScamMind, no universal cross-rail coverage, and no disclosed MITS implementation |

## ScamMind-specific dimensions

| Dimension | Proposed meaning | Example observation and counter-evidence |
| --- | --- | --- |
| Contextual risk | [PROPOSED] Inconsistency between stated payment purpose, relationship, destination and surrounding events | Synthetic example: an alleged job requires a personal transfer; an independently verified explanation may contradict that interpretation |
| Cognitive manipulation risk | [PROPOSED] Evidence of pressure or influence reducing the user's opportunity to assess the request | Synthetic candidate cues: urgency, authority claims, secrecy, emotional pressure or instructions to ignore warnings; not source-defined labels or validated diagnoses |
| Transaction / payee / behavioral / shared intelligence / system-flow evidence | [PROPOSED] Separate views with explicit coverage and provenance | A verified name match, an unverified report and an unavailable network feed must not become equivalent binary inputs |

[DERIVED] Authentication and a matching payee name do not answer whether the surrounding
request is deceptive (APP pp.1-2; CoP definition, MEASURES p.5). [PROPOSED] Keep evidence that
supports and contradicts a concern, distinguish observation from interpretation, and show
which questions the evidence cannot answer.

## Context availability is task-relative

[PROPOSED] Full Context means coverage sufficient for an explicitly defined assessment task,
not omniscience or guaranteed truth. Partial Context means some relevant context is available
but material questions remain. No Context means relevant purpose/circumstance information is
not yet supplied; technical transaction signals might still exist. A complete conversation does
not imply access to bank-wide or operator-wide intelligence. Coverage criteria remain an open
decision in [system design](system-design-principles.md#unresolved-decisions).

[PROPOSED] Missingness must distinguish not provided, access unavailable, user declined,
lookup failed, and stale information. An unavailable payee check is not a negative check;
no observed warning signs is not proof of safety. Failed or missing input must not silently
become a zero score, an empty verified record, or permission to execute a payment.

## Suggested evidence and assessment contracts

[PROPOSED] All TypeScript below is documentation-only. The conversation pointer mirrors the
existing Python `EvidenceReference` field names; a future adapter must preserve its paired
offsets, original text, Python Unicode code-point `[start_char, end_char)` convention and
resolution validation. External records need a distinct authorized source reference; do not
fabricate a conversation span for institutional intelligence. This does not change shared contracts.

```typescript
export interface ConversationEvidencePointer {
  conversation_id: string;
  message_id: string;
  start_char?: number;
  end_char?: number;
}

export type EvidenceOrigin =
  | { kind: "CONVERSATION"; reference: ConversationEvidencePointer }
  | { kind: "EXTERNAL"; provider: string; recordRef: string };

export interface EvidenceItem {
  id: string;
  assertion: string;
  origin: EvidenceOrigin;
  collectedAt: string;
  sourceGeneratedAt?: string;
  verification: "UNASSESSED" | "CORROBORATED" | "DISPUTED";
}

export interface MissingInformation {
  subject: string;
  reason: "NOT_PROVIDED" | "NOT_ACCESSIBLE" | "DECLINED" | "FAILED" | "STALE";
  clarifyingQuestion?: string;
}

export type RiskDimension =
  | "TRANSACTION" | "PAYEE" | "BEHAVIORAL" | "SHARED_INTELLIGENCE"
  | "SYSTEM_FLOW" | "CONTEXTUAL" | "COGNITIVE_MANIPULATION";

export interface RiskFinding {
  dimension: RiskDimension;
  status: "INDICATORS_PRESENT" | "NO_INDICATORS_IN_AVAILABLE_EVIDENCE"
    | "UNASSESSED" | "CONFLICTING_EVIDENCE";
  supportingEvidenceIds: readonly string[];
  contradictingEvidenceIds: readonly string[];
  limitations: readonly string[];
}

export type RiskConfidence =
  | { kind: "NOT_CALIBRATED"; explanation: string }
  | { kind: "CALIBRATED"; probability: number; targetEvent: string;
      horizon: string; calibrationRef: string };

export interface RiskAssessmentDraft {
  schemaVersion: "draft-0.1";
  designStatus: "PROPOSED";
  contextMode: "FULL" | "PARTIAL" | "NONE";
  assessedAt: string;
  evidence: readonly EvidenceItem[];
  findings: readonly RiskFinding[];
  missingInformation: readonly MissingInformation[];
  confidence: RiskConfidence;
  reviewDisposition: "CONCERN_PRESENT" | "INSUFFICIENT_INFORMATION"
    | "NO_CONCERN_IDENTIFIED_IN_AVAILABLE_EVIDENCE";
}
```

[PROPOSED] A future runtime validator must check nonblank IDs, timestamp formats, unique
evidence IDs, referential integrity, paired/bounded conversation offsets, and representation
of every dimension as assessed or explicitly unassessed. A finding with indicators needs
supporting evidence; conflicting findings must preserve both sides. Human reports remain
reports unless independently corroborated; model interpretations should link back to observations.
Typed declarations alone do not enforce these constraints.

[PROPOSED] Confidence describes support for a **specified target**, not risk severity or a
model's persuasive tone. Default to NOT_CALIBRATED; the calibrated variant is reserved for
future empirical validation with probability in [0,1], a target/horizon and calibration evidence.
No such probability estimator exists in the current repository. Review dispositions are
assessment statements; none is a payment approval, a safety guarantee, or enforcement authority.

## Multi-source aggregation without invented weights

[PROPOSED] An initial design should preserve dimension-level findings and an evidence graph
before selecting a numeric aggregator. Deduplicate repeated/shared reports, record common
origins, scope observations to a time/payee/transaction, and expose conflicts. Multiple feeds
copying one report are not independent corroboration. Data-access failure must remain distinct
from reassuring evidence.

[PROPOSED] A versioned decision policy may later use those findings to recommend clarification,
verification, warnings or review. Weights, thresholds, confidence calibration, score fusion,
temporal expiry and disagreement handling require data and evaluation; this briefing validates
none of them. Do not add dimension scores together or multiply correlated probabilities as if
independence and calibration had been established. Policy selection remains unresolved, not
an algorithm attributed to the author.
