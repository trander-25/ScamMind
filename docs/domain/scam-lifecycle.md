# Scam lifecycle and stakeholder visibility

Source edition and locator keys: [source map](README.md#source-map).

## Source lifecycle

[SOURCE] The briefing describes an organized APP scam operation in three stages, adapted
from Moody's (2024): set-up, scam execution, and money laundering (INV, p.2; EN6 p.7).
Figure 1 is an explanatory example, not a state-machine implementation or empirical transition model.

| Stage | Activities in the briefing | Financial-system touchpoint | Opportunities and owners |
| --- | --- | --- | --- |
| Set-up | Acquire call/data-center resources, profiles, contact lists and mule accounts; accounts may be opened with stolen/synthetic identity, taken over, or supplied by recruits | Bank A holds the account later receiving funds | [SOURCE] Receiving/potential receiving institution: identity verification, account-access controls and mule education (INV pp.2-4; MEASURES pp.4-5) |
| Scam execution | Contact and manipulate the victim into initiating a payment; Bank B sends through the FPS to Bank A | Sending bank, receiving bank, and FPS operator observe different parts of the payment | [SOURCE] Sending institution/operator: education, CoP, risk assessment and sharing intelligence (FIG1 pp.3-4; MEASURES pp.5-6) |
| Money laundering | Move proceeds out of the mule account or convert them into other assets to conceal their origin | Bank A observes account movement; operator visibility depends on rails/access | [SOURCE] Receiving institution/operator: monitoring, investigation and appropriately authorized account action (INV p.4; MEASURES p.6; EN8 p.7) |

The following Mermaid diagram paraphrases the **source example**, with no proposed software components.

```mermaid
flowchart LR
    Setup["1. Set-up: acquire mule account at Bank A"]
    Execution["2. Execution: manipulate victim"]
    Laundering["3. Laundering: move or convert proceeds"]
    Setup --> Execution --> Laundering
    Execution --> Victim["Victim instructs Bank B"]
    Victim --> Sender["Bank B: sending institution"]
    Sender --> FPS["Fast payment system"]
    FPS --> Receiver["Bank A: receiving institution"]
    Receiver --> Mule["Mule account"]
    Mule --> Laundering
```

[DERIVED] Treat stages as an operation-level analytical model, not a guarantee that every
observed case progresses linearly or that actors stop setting up accounts once execution starts.
A single conversation or payment may reveal only fragments; do not assign an exact stage from
insufficient evidence or confuse these stages with the separate placement/layering/integration
terminology used to describe laundering itself (EN8 p.7).

## Visibility is scoped, not shared by default

| Actor | Source-supported view | Boundary relevant to ScamMind |
| --- | --- | --- |
| Victim / sender | [SOURCE] Receives the scam contact and initiates the instruction in the illustrated execution (FIG1 pp.3-4) | [DERIVED] Knows some narrative but may be deceived or unwilling/unable to supply it; no guaranteed account-network view |
| Sending institution, Bank B | [SOURCE] Receives the instruction and sends funds; may use available payee attributes/biometrics (INV p.4; MEASURES p.5) | [DERIVED] Recipient intelligence requires actual access; no assumption of full receiving-account history |
| Receiving institution, Bank A | [SOURCE] Opens/hosts accounts and observes subsequent account movement (INV p.4; MEASURES p.6) | [DERIVED] Can investigate its accounts; does not automatically see the victim's off-platform manipulation |
| FPS operator | [SOURCE] Sees transactions within its network and may see additional rails where accessible (INV p.4; MEASURES pp.5-6) | [DERIVED] Broader network visibility than an individual participant is not universal visibility of every rail or communication channel |
| Telecom/digital platforms/law enforcement | [SOURCE] Relevant to broader prevention beyond financial controls (CONCLUSION p.7) | [DERIVED] Cooperation does not itself grant ScamMind access, investigatory authority, or account-control rights |

## Proposed ScamMind boundary

[PROPOSED] Primary responsibility: assist the user **before payment execution** using information
they choose to provide and signals an integration is permitted to access. Detecting account
networks, determining criminal liability, executing settlement, freezing accounts and performing
AML investigations remain institution/operator/legal responsibilities. Post-event reports may
inform later authorized intelligence workflows; they do not retroactively prevent a settled transfer.

```mermaid
flowchart TD
    Context["User-provided context"] --> Assessment["Proposed ScamMind assessment"]
    Signals["Authorized institution signals, if available"] --> Assessment
    Assessment --> Assistance["Warning, clarification or independent verification guidance"]
    Assistance --> Reassessment["Reassess when new evidence arrives"]
    Assessment -.->|Evidence handoff under an agreement| Institution["Institution decision boundary"]
    Institution --> Authority["Institution-owned payment or account action"]
```

[PROPOSED] The second diagram is conceptual product design, not implemented architecture.
Evidence transfer must retain its source, observed time, uncertainty and access restrictions.
Interventions are defined in [intervention strategies](intervention-strategies.md); data
availability and unknown stage handling are defined in [risk assessment](risk-assessment.md).
