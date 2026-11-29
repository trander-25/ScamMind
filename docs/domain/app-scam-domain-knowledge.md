# APP scam domain knowledge

Source edition and locator keys: [source map](README.md#source-map).

## Authorization, payment direction, and fast payments

[SOURCE] An authorized push payment scam involves deception or manipulation of an authorized
account user into instructing their institution to transfer funds to a fraudster-controlled
account. Authorization describes who initiated/instructed the payment; it does not establish
that the user's underlying understanding or purpose was truthful. The briefing distinguishes
authorization and push/pull as separate axes (APP, pp.1-2). The complete classification belongs
in [scam taxonomy](scam-taxonomy.md).

[SOURCE] Fast payments provide around-the-clock service and instant or near-instant funds
availability. For most such payments, interbank settlement is irrevocable. Fast access to
proceeds and rapid onward movement make recovery especially difficult (INTRO p.1; APP p.2).
Endnote 3 says most FPS, including those in the United States, offer push payments only (p.7);
it does not establish a universal rule for every payment rail.

[DERIVED] Distinguish **authorization**, **funds availability**, **settlement finality**,
**recovery**, and **reimbursement** in subsequent designs. An irrevocable original transfer
does not mean every recovery avenue or separate compensation process is impossible: the
briefing also discusses timely intervention that may allow funds to be clawed back (MEASURES,
p.6). Neither recovery nor reimbursement should be promised to a user.

## Why authentication and vigilance are insufficient

| Finding | Provenance and implication |
| --- | --- |
| An APP victim initiates the payment themselves; an unauthorized payment is initiated by the fraudster | [SOURCE] APP, pp.1-2. [DERIVED] Successful authentication can coexist with manipulated intent. |
| Strong authentication and behavioral biometrics can reduce account takeover | [SOURCE] MEASURES, pp.4-5; EN10 p.8. These controls address access assurance; the briefing also separately discusses scam risk assessment. |
| Even vigilant consumers can be deceived as scams become more realistic | [SOURCE] INV p.2; EN5 p.7 mentions caller ID spoofing and AI voice cloning. |
| Protection requires more than making the user solely responsible for spotting fraud | [DERIVED] From INV p.2: design complementary institution-level and user-assistance controls. Do not interpret user error as sufficient causal explanation. |
| A biometric anomaly is evidence requiring interpretation, not a diagnosis of coercion | [DERIVED] MEASURES pp.4-5 describes possible anomalies, not a validated psychological classifier or a universal fraud rule. |

## Protection and economic effects

[SOURCE] The briefing describes limited liability protection for APP victims in many
jurisdictions, including its discussion of the United States, in contrast with unauthorized
payments (APP, p.2). This is a historical account in a November 2024 briefing, not a maintained
statement of present law. Rules, standards and liability incentives may influence institutions'
willingness to implement protections (MEASURES, pp.6-7).

[SOURCE] APP scams cause consumer financial losses and require investigation resources at
both sending and receiving institutions. Fear of scams may shift users to alternatives offering
fewer benefits or higher costs, reducing the net societal benefit of fast payments (APP, p.2).
Mitigation also has operating costs and should be assessed for cost-benefit tradeoffs
(MEASURES, pp.6-7). The briefing does not quantify a general net return on mitigation spending.

## Source-reported numbers and their limits

| Claim preserved from the briefing | Attribution and scope | Do not infer |
| --- | --- | --- |
| More than USD 206 million in 2023 transactions disputed as scams; victims bore more than 80% of losses | [SOURCE] INTRO p.1 cites U.S. Senate (2024); customers of the three largest participating Zelle banks, not every FPS or bank | A global loss rate, adjudication of every dispute, or ScamMind performance |
| A pilot detected 56% of APP scam transactions | [SOURCE] MEASURES pp.5-6 cites Featurespace (2024) about a Pay.UK pilot | An experiment run by Toh, a published ScamMind baseline, precision/F1, loss reduction, or transferable performance |

[DERIVED] The briefing supplies neither the pilot's dataset/sample size, split, model details,
decision threshold, nor sufficient error counts to reproduce that result. Preserve the source's
limited detection statement; do not reconstruct a benchmark from this briefing.

## Information visibility

[SOURCE] In Figure 1, Bank B sends the victim's funds to a mule account at Bank A. The operator
observes flows within its network; Bank A observes its account's onward movement. Operator
visibility of onward or cross-system movement is conditional on the rails it can observe
(FIG1, pp.3-4; MEASURES, p.6). Some operators combine additional rails; this is not universal.

[DERIVED] An institution's financial signals and a user's off-platform narrative are different
views of the same event. Neither a sender's app nor ScamMind automatically has receiving-bank,
operator-wide, telecom, messaging, or cross-rail data. Model unavailable access explicitly rather
than substituting an assumed clean result. See [risk assessment](risk-assessment.md).

[SOURCE] Financial-sector controls address the financial parts of scam operations; telecom,
digital platforms and law enforcement are also relevant to a broader response (CONCLUSION,
p.7). [PROPOSED] ScamMind should assist before payment and pass evidence through authorized
interfaces, while leaving settlement, account investigation and enforcement with their owners.
