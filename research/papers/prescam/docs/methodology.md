# Methodology và technical requirements

Nguồn chính: supplied arXiv v1, pp.1–25. Printed page = PDF page. Vocabulary provenance theo root
policy; native public demo/source là nguồn bổ sung có commit riêng.

| ID | Provenance / source | Behavior, input → output | Acceptance |
| --- | --- | --- | --- |
| PC01 |EXPLICIT §3/A pp.4,14 |Three-stage representation;9 PTs, multiple PTs/action |Known exact labels, nullable missing sections; no invented rounds |
| PC02 |EXPLICIT §4/F pp.4–5,19–21 |Report → initial_contact/engagement/outcome, verbatim aligned |Each paper-profile engagement has PT and exact source quote |
| PC03 |EXPLICIT E p.18 |Description → RESULT:YES/NO multi-round interaction |Strict parser, invalid≠NO; extra states tagged EXTENSION |
| PC04 |EXPLICIT F pp.20–21 |Original report + previous structure → reviewed structure |Eight criteria preserved; original remains source of truth |
| PC05 |EXTENSION task/privacy |Redacted observations/evidence/audit/export |Raw immutable, no sensitive output by default; unknown supported |
| PC06 |EXPLICIT §5.1, H.1 pp.6,21–22 |Observed prefixes → termination proximity [0,1] |No future outcome/text in input; no fraud probability claim |
| PC07 |EXPLICIT H.1 pp.21–22 |80/20 by Scam ID, no validation; model params preserved |No overlap; no training performed in task |
| PC08 |EXPLICIT source data.py/config |Pair training/all testing, k=1, successful-scams filter |Separate source profile, round index offset visible |
| PC09 |EXPLICIT §5.2/H.2 pp.7,22–25 |Boundary likelihood scores → first prefix≥.9 |Configurable, missing scores/empty context abstain |
| PC10 |EXPLICIT §5.1 + source metrics.py |Labels/scores → ROC-AUC/AP/AT@FPR.1 |Threshold test-calibrated paper profile; report achieved FPR/coverage |
| PC11 |EXPLICIT §5.2/H.2 |Saved gold/predictions/judge hits → action/PT coverage/precision |Per-case macro; exact hit-vector lengths; order-insensitive limitation |
| PC12 |EXTENSION task §14 |Observed evidence → defensive categories/hypotheses/verification |No generated scam actions/dialogue; empty context insufficient |
| PC13 |EXTENSION evaluation |Grounding/temporal consistency/abstention |Names separate from paper metrics, no invented human rubric |
| PC14 |UNDISCLOSED original resources |Full dataset/checkpoints/exact runtime environment |Blocked until authorized access; demo≠full benchmark |

## Research logic

Raw BBB retrospective narratives are filtered for multi-round dialogue or descriptions, structured
into observed stages and reviewed. Final labels inherit narrative omission/recall and LLM annotation
errors; a polished structure is not independent ground truth. Reflection can improve or worsen
individual records, so local audit preserves both versions and deterministic validity separately.

Termination includes final demands or detection/ending, not only successful money loss. PT occurrence
is not proof of fraud; benchmark focuses already suspicious/scam-related conversations, not a benign
vs scam screening task. Limited Task2 gets gold remaining-action count, information unavailable in
normal deployment. Runtime implements defensive adaptation only; original generative task/prompts
are documented by reference and offline stored predictions can still be evaluated.

Appendix G in supplied v1 has a heading without rendered additional examples; do not invent missing
examples. Final conference adds material and changes table numbering; version comparison is explicit.
