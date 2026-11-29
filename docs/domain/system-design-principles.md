# System design principles and proposed requirements

Source edition and locator keys: [source map](README.md#source-map). All design requirements,
component roles and decisions below are **[PROPOSED]** unless explicitly labelled otherwise.
They are implementation-oriented context, not an accepted product architecture or implementation plan.

## Design basis and system boundaries

[SOURCE] The briefing argues for active financial-institution/operator roles in addition to
consumer vigilance (INV p.2), stage-specific mitigations (MEASURES pp.4-6), cost-benefit
assessment and appropriate incentives (pp.6-7), and broader industry cooperation (CONCLUSION p.7).

[DERIVED] Authentication, scam assessment, transaction monitoring and AML address related
but distinct questions. A sender-facing contextual assistant should complement these systems,
not claim that successful authentication proves intent or that a conversation reveals the
operator's full account network. Access and authority must be established per integration.

| Proposed boundary | Responsibility | Excluded responsibility |
| --- | --- | --- |
| Context intake and evidence mapping | Normalize permitted context/signals with source, time and missingness | Silent scraping, presumed partner access, fabricated observations |
| Context/risk interpretation | Produce dimension findings, conflicts, uncertainty and reasons | Autonomous settlement, categorical safety guarantees, legal liability decisions |
| Intervention recommendation | Explain concerns, request clarification, suggest verification or review | Claim an account was blocked or money recovered without confirmed institutional action |
| Institution integration | Exchange approved signals/advisories through documented public interfaces | Bypass authentication, fraud detection, transaction monitoring or AML owners |
| Research/evaluation | Compare methods and interventions under explicit protocols | Treat source examples/pilots or synthetic fixtures as ScamMind efficacy results |

```mermaid
flowchart LR
    User["Permitted user context"] --> Evidence["Evidence and missingness representation"]
    Partner["Authorized partner signals"] --> Evidence
    Evidence --> Reasoning["Context and risk interpretation"]
    Reasoning --> Policy["Versioned advisory policy"]
    Policy --> Assist["User assistance or review recommendation"]
    Assist --> Update["New information and reassessment"]
    Update --> Evidence
    Policy -.->|Approved integration boundary| Host["Host institution decision"]
    Host --> Controls["Existing authentication, fraud, monitoring and AML controls"]
```

[PROPOSED] These are logical responsibilities, not new services, packages, interfaces or
database choices. Future code should follow the repository's
[dependency rules](../architecture/DEPENDENCY_RULES.md) and Modular Monolith approach, reuse
existing shared contracts/providers where appropriate, and avoid direct research imports into
product pipelines. A documented candidate is not a promoted capability; apply the
[promotion gate](../integration/PROMOTION_GATE.md) when methods are selected.

## Functional requirements

| ID | Proposed requirement / acceptance direction | Basis and owner document |
| --- | --- | --- |
| DK-F01 | Keep authorization, direction, suspected-scam status and narrative annotations distinct; retain unknown/conflicting classifications | APP pp.1-2; [taxonomy](scam-taxonomy.md) |
| DK-F02 | Represent Full/Partial/No Context relative to declared information needs, separately from institution-signal coverage | Inference from INV pp.2-4 visibility; [risk assessment](risk-assessment.md) |
| DK-F03 | Preserve evidence origin/time and missingness; do not convert failed/unavailable checks to reassuring observations | MEASURES pp.5-6 conditional data; risk assessment |
| DK-F04 | Expose supporting and contradictory evidence with assessment limitations; abstain from an unsupported confident conclusion | Project reasoning/uncertainty requirement; risk assessment |
| DK-F05 | Keep CoP outcomes and report status faithful to their provider; no-match, unavailable and service failure remain distinct | MEASURES p.5; EN12 p.8; [interventions](intervention-strategies.md) |
| DK-F06 | Select explanations, optional questions, verification guidance or institution-review recommendations through a reviewable policy | Source warning/education measures p.5 plus project extensions; interventions |
| DK-F07 | Reassess explicitly when context or signals change, with input/policy/model versions available for traceability | Project reproducibility requirement; risk assessment |
| DK-F08 | Separate advisory output from institution-owned payment/account action; require an authorized integration and confirmation before reporting execution | Source rule-dependent actions p.6/EN14 p.8; interventions |

[PROPOSED] Acceptance direction is not a completed test suite or claim of deployed behavior.
Specific public schemas, runtime validation, user interaction rules and policy semantics must
be reviewed before implementation. Do not turn the TypeScript sketches into production APIs
without compatibility and source-semantics review.

## Non-functional requirements and tradeoffs

| ID | Proposed principle | What implementation/evaluation must resolve |
| --- | --- | --- |
| DK-N01 | Privacy and data minimization | Justify each context/signal field; establish lawful/authorized access, retention, deletion, redaction and sharing scopes for the deployment; avoid routine raw conversation/biometric logging |
| DK-N02 | Timing appropriate to fast payments | Place assistance before the host execution boundary where integration permits; measure latency/timeout behavior and agree a budget, rather than invent a universal deadline |
| DK-N03 | Honest degradation | Preserve unknown/stale/failed statuses; make inability to assess visible. No silent safe fallback; host decides any payment continuation/hold under its policy. |
| DK-N04 | Security and control separation | Treat narratives and external text as untrusted data; validate structured model output; prevent prompt text from authorizing institution actions; protect credentials/access controls |
| DK-N05 | Explainability, accessibility and respect | Link reasons to observations, use understandable/non-blaming copy, support stopping/declining and evaluate locale/accessibility needs rather than assuming multilingual safety |
| DK-N06 | Auditability and reproducibility | Retain authorized references and required versions with access controls; distinguish source facts, proposed assumptions, test fixtures and measured results |
| DK-N07 | Sustainable operating cost | Measure inference, signal lookup, review, support and integration costs against appropriate benefits; include false-positive friction, false negatives and displaced burden |

[DERIVED] Biometrics and intelligence sharing can increase protection while also increasing
data handling and coordination requirements (MEASURES pp.4-6). [PROPOSED] Prefer the minimum
authorized derived signal where sufficient, with provider scope and recency, over importing
raw telemetry or whole account histories. Define whether data may be used for inference,
retention, cross-institution sharing or training separately; one permission does not imply all.

[SOURCE] The briefing states that mitigations add operating costs and that institutions/operators
should evaluate cost-benefit and incentives (MEASURES pp.6-7). [PROPOSED] Subsequent evaluation
should compare suitable baselines, track evidence/coverage failures and intervention burden,
and distinguish observed outcomes from causal benefit estimates. Neither the cited 56% pilot
result nor a synthetic demo establishes ROI, prevented loss or a product target for ScamMind.

## Integration opportunities and constraints

| Integration | Potential input/output | Required decision before implementation |
| --- | --- | --- |
| User application | Voluntarily supplied purpose, narrative and clarification responses; advisory display | Consent/access policy, task coverage, accessibility and stop behavior |
| Sending institution | Authorized transaction/payee/CoP or derived behavioral signals; advisory/review request | API availability, signal meaning, latency, jurisdiction/rail policy and action ownership |
| Receiving institution / shared-intelligence service | Permitted account reports or risk attributes | Report quality/appeal/update semantics, confidentiality, permissions and source lineage |
| FPS operator | Authorized network-derived signals | Actual coverage/rail visibility, partnership agreement and permitted use; no assumed access |
| Existing research methods | Candidate elicitation or extraction capability through a public adapter | Evaluation, schema mappings, fidelity gaps and accepted promotion ADR; preserve CASE separately |

## Unresolved decisions

| ID | Decision still required | Evidence/owner needed |
| --- | --- | --- |
| DK-D01 | Required context and mode transitions, including declined answers and conflicting narratives | Product/research task definition; coverage examples and user studies |
| DK-D02 | Canonical domain contract, Python/TypeScript mapping, enum evolution and adapters | Contract owners; existing shared contracts and research-specific mappings |
| DK-D03 | Risk labels, ground truth, aggregation, calibration, expiry and decision thresholds | Suitable data, annotation/evaluation protocol and method comparison; no validated source values exist |
| DK-D04 | Exact authority for holds/blocks/limits and present-day reimbursement wording | Host institution, applicable jurisdiction/rail rules and appropriate review; the 2024 briefing is insufficient |
| DK-D05 | Collection/retention/sharing/training scopes and sensitive-data treatment | Deployment-specific privacy/security/legal ownership and partner agreements |
| DK-D06 | Intervention policy, minimal questions, stopping/decline rules and outcome measures | Product design with safety/accessibility evaluation; no source-defined cognitive rubric |
| DK-D07 | Latency, availability, timeouts, host fallback, operational cost and review capacity | Host integration and measured system constraints, not speculative SLO numbers |
| DK-D08 | Which research capabilities, if any, enter the product | Comparative evidence and accepted architecture decision; documentation alone grants no promotion |

[PROPOSED] These decisions are intentionally open. This task completes a domain documentation
foundation, not a product phase, research algorithm reproduction or authorization to implement
the proposed components. Future tasks should select a bounded requirement, resolve the relevant
decisions and update the owner document together with code and verification.
