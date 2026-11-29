# Intervention strategies

Source edition and locator keys: [source map](README.md#source-map). Risk observations are
defined in [risk assessment](risk-assessment.md); stakeholder ownership in [scam lifecycle](scam-lifecycle.md).

## Mitigations discussed in the source

| Measure | Intended effect and owner | Source scope / limitation |
| --- | --- | --- |
| Customer education about mule recruitment | Receiving/potential receiving institutions help customers recognize recruitment, including disguised job offers | [SOURCE] MEASURES p.5. Education is a mitigation, not a guarantee that vigilance defeats manipulation. |
| APP education and in-transaction warnings | Sending institutions/operators explain red flags; alerts can appear while the user initiates payment | [SOURCE] MEASURES p.5; EN11 p.8. No exact warning trigger, wording, rate or proven conversion effect is supplied. |
| Confirmation of Payee | Sending institution helps compare the intended recipient with the account holder before execution; operators can support the service | [SOURCE] MEASURES p.5; EN12 p.8. Hong Kong's masked-name return and the UK's matching response are different examples. |
| Risk-based alerts | Institution uses available payee/transaction/behavioral information to warn about a potentially risky payment | [SOURCE] MEASURES pp.5-6. No source-defined score or threshold. |
| Information sharing | Institutions/operators share suspicious/reported account intelligence for alerts and analysis | [SOURCE] MEASURES p.6. Reporting status, access and permissions must not be treated as proof of guilt. |
| Payment holds or blocking | Institutions may hold for analysis or block listed destinations where FPS rules allow | [SOURCE] MEASURES p.6; EN14 p.8. Authority depends on the system; this is not a general power granted to ScamMind. |
| Receiving-account monitoring and action | Receiving institutions investigate suspected laundering, potentially freeze then close accounts when evidence warrants | [SOURCE] MEASURES p.6. These are institution-owned functions, distinct from a sender-facing warning. |

[SOURCE] Endnote 14 gives historical Pix examples: up to 30 minutes during the day or one hour
at night for risk analysis, rejection of transactions not deemed secure, and risk-based limits
(p.8). The same note distinguishes limits that reduce losses from prevention of scams.
[PROPOSED] Treat these as jurisdiction/system examples as described in 2024, not defaults for
ScamMind, current operating permissions, or an instruction to delay every suspicious payment.

## What a payee check can and cannot establish

[SOURCE] Endnote 12 describes UK outcomes as perfect match, close match, no match or unavailable;
Hong Kong's example returns a partially masked account-holder name (p.8). The briefing does not
define a universal CoP API or shared matching algorithm.

[DERIVED] A match checks name/account correspondence, not the truth of a job, romance, product
or impersonation story; mule accounts may have real identity holders (INV p.4). A mismatch is
a reason to verify, not conclusive fraud evidence; unavailable is not no-match or clean.
[PROPOSED] Preserve provider-native outcomes and distinguish not requested, service failure
and unavailable matching in any future adapter. Never generate a successful CoP result from an LLM.

## ScamMind-specific assistance

All rows below are **[PROPOSED]**, not interventions evaluated by the briefing.

| Assistance | Triggering information, without a validated numeric threshold | Expected behavior / restraint |
| --- | --- | --- |
| Context-aware warning | Specific evidence indicates a concern | Explain the relevant concern, its source and uncertainty; avoid generic alarm or unsupported accusation |
| Clarifying question | A material unknown prevents assessment | Ask a minimal, non-leading question and allow decline; do not invent the missing answer |
| Cognitive intervention | Evidence suggests urgency, authority pressure, secrecy or emotional leverage | Create space to reflect on the request without shaming the user, diagnosing them or claiming manipulation is proven |
| Independent verification guidance | Identity, purpose or destination cannot be corroborated | Suggest verification through an independently obtained trusted channel, not contact details supplied only by the disputed request; do not promise verification succeeded |
| Reassessment | New information, verified signals, contradictions or a changed payment context arrive | Recompute the evidence view with a new assessment version; retain the original reasoning for audit subject to privacy policy |
| Institution review handoff | Concern requires data or authority outside ScamMind | Send only permitted evidence and uncertainty; the institution decides any payment/account action |

[PROPOSED] Synthetic warning illustration: "You described being asked to pay before starting
a job. We cannot verify the recipient's identity from this information. Can you confirm the
request through a contact channel obtained independently?" This is example product copy, not
the author's wording or evidence that a payment is fraudulent. Tone, accessibility, timing and
effectiveness require evaluation before deployment.

## Full, partial and no-context handling

All strategies in this table are **[PROPOSED]**; context mode does not itself determine scam status.

| Mode | Appropriate first action | Reassessment and stopping condition |
| --- | --- | --- |
| Full Context | Use available observations to explain specific concerns or state that none was identified within the observed evidence; surface contradictions and technical coverage limits | Ask only if a new material gap arises. Full coverage is not guaranteed truth or payment safety. |
| Partial Context | Explain what is unknown; ask a small number of focused, optional questions; use a specific warning if evidence already supports it | Reassess when an answer or institution signal arrives. If the user declines or remains uncertain, preserve insufficient-information status. |
| No Context | Offer a brief neutral explanation of why purpose/circumstances matter and request minimal context if the user wishes; report any separately available technical concern | Do not label the transaction safe or fraudulent solely due to missing narrative. Use general verification guidance if context remains absent. |

[PROPOSED] No numeric question budget, model confidence cutoff, warning threshold or forced
delay is selected here. User-requested stopping, distress, unsupported language, data-service
failure and unresolved contradictions require a deliberate product policy, rather than endless
questioning or an invented confident answer. Warning dismissal is neither verified intent nor
evidence that risk was removed.

## Authority boundary

[PROPOSED] ScamMind may produce an **advisory recommendation**. Any hold, limit, block, freeze
or account action requires a host institution's separately authorized policy, current applicable
rules, and an execution interface owned by that institution. Distinguish recommendation,
requested action and confirmed action in future contracts; never display an unconfirmed action
as completed. This task creates none of those execution interfaces or permissions.

[PROPOSED] Evaluate interventions for factual correctness, user comprehension, burden,
accessibility, false alarms and actual decision outcomes. A cancelled payment, clicked warning
or longer conversation alone does not prove a prevented scam or financial-loss reduction.
