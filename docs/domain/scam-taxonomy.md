# Scam taxonomy

Source edition and locator keys: [source map](README.md#source-map).

## Two independent classification axes

| Axis | Source meaning | Important distinction |
| --- | --- | --- |
| Authorization | [SOURCE] The authorized account user initiates the payment, or an unauthorized fraudster does so after obtaining access (APP, p.1) | [DERIVED] Authentication success alone does not classify the scam or prove informed intent. This classification is not a legal liability judgment. |
| Payment direction | [SOURCE] The sender instructs their provider to push funds, or the counterparty's provider draws funds using supplied payment information (APP, p.1) | [DERIVED] Direction is a payment mechanism, not who persuaded the user, a scam narrative, or a risk level. |

[SOURCE] Crossing these dimensions gives four categories, explicitly listed at APP p.2.

| Category | Authorization / direction | Mechanism | Example status |
| --- | --- | --- | --- |
| Authorized push / APP | Authorized / push | Deceived account user instructs transfer to the fraudster | [SOURCE] Romance example in FIG1 pp.3-4; imposter, employment and marketplace examples named in APP p.2 |
| Unauthorized push | Unauthorized / push | Fraudster with account access initiates a push | [SOURCE] Definition from APP pp.1-2; [PROPOSED] synthetic example: acquired credentials used to send a transfer |
| Authorized pull | Authorized / pull | Deceived authorized user initiates/authorizes a fraudulent draw; counterparty's provider pulls | [SOURCE] Category from APP pp.1-2; [PROPOSED] synthetic example: user approves a deceptive debit arrangement |
| Unauthorized pull | Unauthorized / pull | Fraudster initiates a pull without the account user's payment authorization | [SOURCE] Category from APP pp.1-2; [PROPOSED] synthetic example: payment details used for an unapproved draw |

[DERIVED] Possession or disclosure of credentials/payment details alone is insufficient to
classify authorization; establish who initiated the actual payment. Distinguish the observed
mechanism from a disputed authorization claim, and retain conflicts for review.

## Narrative examples are a separate dimension

| Example | Meaning supported by this briefing | Source |
| --- | --- | --- |
| Imposter/impersonation | Deception about identity; CoP is discussed as useful particularly for impersonation scams | [SOURCE] APP p.2; MEASURES p.5 |
| Employment/money-mule recruitment | Some mule scams resemble jobs and participants may be unaware they are laundering proceeds | [SOURCE] APP p.2; MEASURES p.5 |
| Online marketplace | Scam examples include deceptive marketplace interactions; fake listings are mentioned | [SOURCE] APP p.2; CONCLUSION p.7 |
| Romance | The victim in Figure 1 is a romance-scam victim; it is an illustration, not a separate evaluated model class | [SOURCE] FIG1 pp.3-4 |

[PROPOSED] These examples should be non-exhaustive narrative annotations, separate from the
four payment categories and from lifecycle stage. The briefing does not publish an exhaustive
scam MO ontology or a cognitive-manipulation label set. Do not turn examples into a closed
research-validated taxonomy or assume a CASE MO value maps directly to a payment category.

## Suggested machine-readable vocabulary

[PROPOSED] The following JSON is a documentation-only draft, not a schema published by the
author or a runtime repository contract. `UNKNOWN` means unresolved classification, not a fifth
payment-scam category, a legitimate payment, or low risk. The four categories apply to an event
suspected/established to involve a scam; ordinary transfers also have direction/authorization.

```json
{
  "schema_version": "draft-0.1",
  "design_status": "proposed",
  "axes": {
    "authorization": ["AUTHORIZED", "UNAUTHORIZED", "UNKNOWN"],
    "direction": ["PUSH", "PULL", "UNKNOWN"]
  },
  "category_by_axes": {
    "AUTHORIZED:PUSH": "AUTHORIZED_PUSH",
    "UNAUTHORIZED:PUSH": "UNAUTHORIZED_PUSH",
    "AUTHORIZED:PULL": "AUTHORIZED_PULL",
    "UNAUTHORIZED:PULL": "UNAUTHORIZED_PULL"
  },
  "unresolved_category": "UNKNOWN",
  "narrative_examples_are_non_exhaustive": true
}
```

## Suggested TypeScript contract

[PROPOSED] This self-contained snippet represents an observation, not payment permission or a
liability conclusion. No TypeScript package, production DTO or shared Python contract is added
by this documentation. Nonblank IDs and runtime validation would require an implementation decision.

```typescript
export enum AuthorizationStatus {
  Authorized = "AUTHORIZED",
  Unauthorized = "UNAUTHORIZED",
  Unknown = "UNKNOWN",
}

export enum PaymentDirection {
  Push = "PUSH",
  Pull = "PULL",
  Unknown = "UNKNOWN",
}

export enum PaymentScamCategory {
  AuthorizedPush = "AUTHORIZED_PUSH",
  UnauthorizedPush = "UNAUTHORIZED_PUSH",
  AuthorizedPull = "AUTHORIZED_PULL",
  UnauthorizedPull = "UNAUTHORIZED_PULL",
  Unknown = "UNKNOWN",
}

export interface PaymentScamClassification {
  schemaVersion: "draft-0.1";
  scamStatus: "SUSPECTED" | "CONFIRMED" | "UNDETERMINED";
  authorization: AuthorizationStatus;
  direction: PaymentDirection;
  category: PaymentScamCategory;
  evidenceIds: readonly string[];
  unresolvedQuestions: readonly string[];
}
```

[PROPOSED] Semantic invariants for a future validator:

- Known axes determine exactly the matching category; either unknown axis requires `UNKNOWN`.
- Category assignment does not upgrade `scamStatus`; its evidence and adjudication are separate.
- Conflicting sources must remain visible rather than being resolved by whichever label arrived last.
- Missing observations and the reason for absence use the evidence/missingness model in
  [risk assessment](risk-assessment.md), not `false`, an empty evidence list labelled verified, or zero risk.
- These enums are project labels with a versioned mapping to source concepts. Changes to a
  later public contract require the repository's contract/ADR review; CASE's own MO schema stays separate.

[PROPOSED] Open decisions: who may mark a scam confirmed, how a non-scam conclusion is
represented outside this scam-classification view, rail-specific authorization semantics,
disputed labels, narrative vocabulary, and mappings to external taxonomies. No source-defined
resolution algorithm is available in this briefing.
