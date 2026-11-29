# Implementation traceability

Provenance chỉ nguồn requirements, không mức thành công experimental reproduction. Trang nguồn
dưới đây là arXiv v1; source có commit riêng. IMPLEMENTED nghĩa code đã thực sự verify trong
offline scope, không model trained hoặc benchmark replicated.

| ID | Provenance / source | Implementation / acceptance | Verification | Status |
| --- | --- | --- | --- | --- |
| PC01 |EXPLICIT §3/A p.4,14 |schemas.py, taxonomy.py, taxonomyJSON;9exactlabels, multilabel, stage/category enums |Taxonomy/nullability/schema tests, JSON export |IMPLEMENTED |
| PC02 |EXPLICIT §4/F pp.4–5,19–21 |PaperStructure, verify_structure, normalize_chain; exact grounded quotes, nonempty PTs |Unsupported/reordered/emptyPT/duplicate tests |IMPLEMENTED structural checks; semantic QC DOCUMENTED_ONLY |
| PC03 |EXPLICIT E p.18 |parse_extraction, Pipeline; strict YES/NO, invalid not NO |NO short circuit, invalid output tests |IMPLEMENTED with fake provider |
| PC04 |EXPLICIT F pp.20–21 |Reflection prompt + audit/fallback;8criteria |Invalid candidate retains valid original; hash/audit |IMPLEMENTED orchestration; semantic improvement NOT_IMPLEMENTED |
| PC05 |EXTENSION task/privacy |Ingestion/privacy/export; CSV/JSON/JSONL, permission/review, raw immutability |Loader/read-only/redaction/export tests |IMPLEMENTED core; HF local adapter PARTIALLY_IMPLEMENTED |
| PC06 |EXPLICIT §5.1/H.1 pp.6,21–22 |ObservedPrefix, TerminationPrediction, ProviderTerminationScorer |Empty context/duplicateJSON/mock tests |IMPLEMENTED interface/mock; real inference NOT_IMPLEMENTED |
| PC07 |EXPLICIT H.1 pp.21–22 |TrainingPlan/models config, case split, no validation |Dry-run/prefix case disjointness |PARTIALLY_IMPLEMENTED; no fitting/checkpoints |
| PC08 |EXPLICIT originalcode data/config |pair/all, k1, scammed_only, prefix formatter |Label/prefix future-leakage tests |IMPLEMENTED local data logic; exact split parity BLOCKED |
| PC09 |EXPLICIT §5.2/H.2 pp.7,22 |BoundaryScoreBackend/DynamicBoundary/threshold selector |First crossing/order/missing score tests |IMPLEMENTED selector; trained RoBERTa BLOCKED |
| PC10 |INFERRED source-resolved AUC distinction |evaluation.ROC/AP/AT/FPR/coverage |Handcheck.75ROC,5/6AP, AT1, firing.5 |IMPLEMENTED; not trajectory-monotonicity reproduction |
| PC11 |EXPLICIT §5.2/H.2 pp.7,23–25 |Saved actions/hit vectors/macro/judge contracts |Direction/vector lengths/strictbool tests |IMPLEMENTED quantitative scaffold/mock; BERTScore/ROUGE PARTIALLY_IMPLEMENTED |
| PC12 |EXTENSION defensive adaptation |forecasting.py bounded hypotheses, refs, recommendations |Demo/unknown/missingcontext tests |IMPLEMENTED rule-based adaptation, not original generator |
| PC13 |EXTENSION evaluation |temporal_consistency, grounding_report, abstention_report |Tiny handexamples/source resolve tests |IMPLEMENTED, not paper metrics |
| PC14 |UNDISCLOSED original resources |Exact curated 11,573/splits/labels/checkpoints unavailable |Manifest source review/public supplement12,237 mismatch |BLOCKED exact benchmark |
| PC15 |EXPLICIT Tables1–9/Figs1–6 |results/reported, paper_results.md |Visual PDF/table transcription and JSON checks |DOCUMENTED_ONLY author results |
| PC16 |EXPLICIT source taxonomy/datasets |PreScam/PsyScam/SMS adapters + raw manifests |100nativevalidated;730/2991 inventories; SMSlabel test |IMPLEMENTED import contracts; no real model processing |

Model families:position-only/TF-IDF fitting functions exist but unexecuted; all neural factories,
local-checkpoint adapters and generic training scaffold remain PARTIALLY_IMPLEMENTED pending optional
runtime and authorized training. Original generative Task2 is NOT_APPLICABLE to requested defensive
runtime; methodology/result preservation is DOCUMENTED_ONLY. Product/cross-paper integration remains proposed.
