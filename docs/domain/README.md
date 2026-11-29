# APP scam domain documentation

[PROPOSED] This directory provides shared reading context for ScamMind research and future
product design. It contains documentation and illustrative contracts only: no implemented
taxonomy, risk engine, intervention service, production integration, or validated product policy.
These seven documents are in technical English as explicitly requested for this task; existing
repository documentation retains its language conventions.

## Source and research provenance

[SOURCE] Primary source: **Ying Lei Toh, _Combating Authorized Push Payment Scams in Fast
Payment Systems_, Federal Reserve Bank of Kansas City, Payments System Research Briefing,
November 15, 2024**. The supplied PDF has eight pages and one figure. Its filename/PDF metadata
contains `Scms`; the printed title correctly uses `Scams`.

| Source record | Value |
| --- | --- |
| Local original | `D:/Projects/ScamMind/Papers/Combating Authorized Push Payment Scms in Fast Payment Systems.pdf` |
| SHA-256 | `f0be29d306f2c5405293c52a203751b6658756e30147d683f07b9a92caa01261` |
| Source edition | Publication dated 2024-11-15; reviewed 2026-11-28 |
| Publisher reference | [Kansas City Fed publication page](https://www.kansascityfed.org/research/payments-system-research-briefings/combating-authorized-push-payment-scams-in-fast-payment-systems/) |
| Review scope | All eight PDF pages, Figure 1, all endnotes, and references; page numbers below match printed/PDF pages |

[SOURCE] The briefing discusses mechanisms and mitigation policy; it does not present an AI
algorithm, training dataset, model architecture, or author-run detection experiment. It also
states that the author's views need not reflect the Federal Reserve Bank or System (p.8).
Statistics and policy examples retain their **2024 source context**; these documents do not
establish current reimbursement rights, payment-system permissions, or jurisdictional rules.

[PROPOSED] Use the original PDF to resolve disputes. The supplied `combating-app-scams.md`
is a secondary summary, not an independent source. Do not import its added claims about a UK
50:50 liability split, mandatory hardware keys, active-call indicators, or universal cross-rail
visibility as findings of this briefing. Verify such topics separately if a later task needs them.

## Source map

The briefing has unnumbered sections. These short locator keys preserve their actual headings.

| Key | Original section or location | PDF pages |
| --- | --- | --- |
| INTRO | Opening context before the first section heading | 1 |
| APP | APP scams in fast payment systems | 1-2 |
| INV | Involvement of FPS operators and participating financial institutions in APP scams | 2-4 |
| FIG1 | Figure 1: operator/financial institution involvement; explanation follows | 3-4 |
| MEASURES | Measures FPS operators and participating financial institutions can adopt to combat APP scams | 4-7 |
| CONCLUSION | Conclusion | 7 |
| EN | Endnotes 1-9 on p.7; 10-15 on p.8 | 7-8 |
| REFERENCES | Bibliographic references, including third-party pilot reports | 8 |

## Claim labels and repository conventions

| Label | Meaning | Existing research provenance equivalent |
| --- | --- | --- |
| `[SOURCE]` | Explicitly supported by the supplied briefing; accompanied by a locator | EXPLICIT |
| `[DERIVED]` | An inference with its supporting source or domain reasoning identified | INFERRED |
| `[PROPOSED]` | ScamMind-specific engineering/product design, including all contract snippets | EXTENSION |

[PROPOSED] A cited recommendation is not a proven intervention effect. A missing technical
detail is not permission to invent the author's implementation: record it as an unresolved gap
(UNDISCLOSED where applicable under the [research policy](../research/PAPER_IMPLEMENTATION_GUIDE.md)).
Keep knowledge labels separate from the provenance of a future user's transaction evidence.

## Document ownership and reading order

| Order | Document | Owns | Read when |
| --- | --- | --- | --- |
| 1 | [APP scam domain knowledge](app-scam-domain-knowledge.md) | Definitions, authorization/finality, visibility limits, source statistics | Establishing the problem and source boundaries |
| 2 | [Scam taxonomy](scam-taxonomy.md) | Two classification axes, four categories, proposed JSON/TypeScript vocabulary | Designing labels or mappings |
| 3 | [Scam lifecycle](scam-lifecycle.md) | Stages, stakeholder visibility/responsibility, Figure 1 interpretation | Placing an integration or intervention |
| 4 | [Risk assessment](risk-assessment.md) | Evidence, context/missingness/uncertainty, proposed assessment contracts | Designing future reasoning or data boundaries |
| 5 | [Intervention strategies](intervention-strategies.md) | Source mitigations, context-specific interventions and authority limits | Designing user assistance or institution handoffs |
| 6 | [System design principles](system-design-principles.md) | Proposed requirements, architecture constraints, privacy/cost tradeoffs, open decisions | Planning implementation work |

[PROPOSED] AI agents should first read [root AGENTS](../../AGENTS.md) and [docs/INDEX](../INDEX.md),
then this README and the relevant owner document. Taxonomy describes **what**; lifecycle locates
**where/who**; risk assessment describes **what is known**; interventions describe **what could
be recommended**; system design defines **constraints and decisions still needed**. Link rather
than duplicating definitions or copying source statistics into every document.

## Scope, dependencies, and extension

[PROPOSED] Allowed content: cited domain facts, reasoned implications, explicitly proposed
contracts and requirements. Excluded content: fabricated experiments, production claims,
unapproved risk weights, executable implementations, copied datasets, or secrets. These docs
depend on source evidence and repository policies; no runtime package depends on this directory.

[PROPOSED] Future implementation must review contracts and decision records first. Reuse the
existing shared `Conversation`/`EvidenceReference` where semantics fit; do not modify CASE's
paper-specific schema or import research implementation directly into product pipelines.
No capability is promoted by documenting it. Record unresolved choices in the system-design
decision register, and update the relevant owner document when evidence or implementation changes.
