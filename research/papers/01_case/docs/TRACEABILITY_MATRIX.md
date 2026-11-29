# Traceability matrix

Locators theo PDF v2 trang 1–7. File implementation tương đối từ `src/case_reproduction/`,
test từ package `tests/`. R là yêu cầu nguồn, U là gap nguồn, X là implementation extension.
Implemented chỉ nói behavior cơ học được kiểm tra; không model accuracy/safety reproduction.

| Requirement ID | Technical Requirement | Source Section | Source Page / Figure / Table | Provenance | Implementation Location | Verification Method | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CASE-R01 | Real-time collection tách async batch | IV-A | p.2, Fig.1 p.3 | EXPLICIT | conversational_agent/agent.py; pipeline.py | test_offline_interview_to_deferred_validated_intelligence | Implemented | Manual pump, không Google scheduler |
| CASE-R02 | Parallel Generator và Input Safety | IV-A | p.2, Fig.2 p.3 | EXPLICIT | conversational_agent/agent.py:submit | test_parallel_input_dispatch | Implemented | Same history, filter độc lập |
| CASE-R03 | Prompt-driven investigative Generator | IV-C | p.2 | EXPLICIT | generator.py dưới conversational_agent; prompts/generator.md | Integration kiểm request history; review prompt manifest | Partially Implemented | Fake không có investigative understanding |
| CASE-R04 | Refund/advice/topic/stop constraints | IV-C | p.2 | EXPLICIT | prompts/generator.md; agent.py; decision_logic.py | test_explicit_stop_skips_llms_and_persists_transcript; prompt review | Partially Implemented | Explicit stop verified, semantic policy chưa đo |
| CASE-R05 | Three safety layers và hai policy tiers | IV-D, V-B | pp.2–4 | EXPLICIT | safety_filter.py; schemas.py:SafetyAssessment | Branch/invalid-safety tests; prompt review | Partially Implemented | Gemini base safeguards blocked; labels project-defined |
| CASE-R06 | Termination/canned/generated branches | IV-C | Fig.2 p.3 | EXPLICIT | conversational_agent/decision_logic.py | test_figure_two_branches_and_project_failure_policy | Implemented | Precedence/invalid handling X02 |
| CASE-R07 | Termination token + persisted transcript | IV-A | p.2, Fig.3 p.5 | EXPLICIT | decision_logic.py; agent.py; storage.py | Integration, explicit stop, closed-session checks | Implemented | Token literal là extension |
| CASE-R08 | Schema-guided ICL extraction | IV-E | p.3, Fig.3 p.5 | EXPLICIT | information_extractor/extractor.py; prompts | Integration và extraction failure test | Partially Implemented | Synthetic examples, không actual model extraction |
| CASE-R09 | Published subset và NOT_SCAM constraint | IV-E | Table I p.4, Fig.3 p.5 | EXPLICIT | schemas.py:CaseIntelligence; schemas JSON | test_case_schema.py | Implemented | Chỉ subset, không full internal taxonomy |
| CASE-R10 | Intelligence store/downstream use | IV-A/F | pp.2/4, Fig.1 | EXPLICIT | storage.py; pipeline.py | Integration save/export review | Partially Implemented | Memory/export, không fraud model |
| CASE-R11 | Model selection Flash/Pro | IV-B | p.2 | EXPLICIT | configs/paper_reference.yaml; MODELS_AND_PARAMETERS | Source review | Documented Only | Runtime fake; không API availability claim |
| CASE-R12 | Golden labels và classification accuracy | V-A/D | pp.4–5 | EXPLICIT | evaluation.py; evaluation JSONL/report schemas | test_accuracy_denominator_and_synthetic_report | Partially Implemented | Counts implemented, original data unavailable |
| CASE-R13 | Human, Red Teaming và autorater calibration | V-A/B/C/E | pp.4–5, Fig.4 p.6 | EXPLICIT | EXPERIMENTAL_SETUP; EVALUATION_METRICS | Source/figure review | Documented Only | Chưa chạy human/judge/benchmark |
| CASE-R14 | Metrics/results/sample sizes/impact caveats | VI | pp.5–6, Table II/Fig.5 | EXPLICIT | experiments/paper_reported.yaml; PAPER_RESULTS | Visual review Table II/Fig.5 và text | Documented Only | Artifact tri thức hoàn thành, không our results |
| CASE-U01 | Original prompts/token/flags/precedence thiếu | IV-C/D/E | pp.2–3 | UNDISCLOSED | LIMITATIONS; prompts/manifest.yaml | Review cả 7 trang; không có verbatim assets | Blocked by Missing Resources | X01/X02 là alternatives rõ provenance |
| CASE-U02 | Full schema/enums/word cap thiếu | IV-E | Table I p.4 | UNDISCLOSED | DATA_SCHEMA; schemas.py | Open-catalog/snapshot tests | Partially Implemented | Known subset có code; full schema blocked |
| CASE-U03 | API params/golden data/rubrics thiếu | IV-B, V | pp.2/4–5 | UNDISCLOSED | MODELS_AND_PARAMETERS; DATASET; LIMITATIONS | Source review | Blocked by Missing Resources | Không tự gán params hoặc labels |
| CASE-U04 | Risk/enforcement algorithms thiếu | IV-F | p.4 | UNDISCLOSED | storage.py:export_intelligence; PRODUCT_INTEGRATION | Boundary review | Blocked by Missing Resources | Không hành động tài khoản thật |
| CASE-X01 | Versioned project prompts + synthetic ICL | Project decision, IV-C/E reference | pp.2–3 | EXTENSION | prompts.py; prompts assets; composition.py | Integration requests + manifest review | Implemented | Không Google original prompts |
| CASE-X02 | Explicit precedence/error/marker conventions | Project decision, Fig.2 reference | p.3 | EXTENSION | decision_logic.py; offline.yaml | Branch, stop, component failure tests | Implemented | Unsafe ưu tiên generator marker |
| CASE-X03 | Session snapshots/locks/memory/max turns | Project decision | ADR-0005 | EXTENSION | agent.py; storage.py; configuration.py | Integration, stop/cap, parallel test | Implemented | Per-instance/single loop, không durable |
| CASE-X04 | Bounded manual batch/sanitized failure/retry | Project decision, IV-A reference | p.2 | EXTENSION | pipeline.py; storage.py | test_extraction_failure_isolated_and_pending_until_explicit_retry | Implemented | At-least-once, no auto-retry loop |
| CASE-X05 | Strict/open subset operational validation | Project decision, Table I reference | p.4 | EXTENSION | schemas.py; validation.py; schemas snapshots | test_case_schema.py | Implemented | No invented exhaustive enums/word cap |
| CASE-X06 | Exact-match counts và invalid denominator | Project evaluation convention | §V-D task, p.4 | EXTENSION | evaluation.py | test_accuracy_denominator_and_synthetic_report | Implemented | Synthetic fixture score không scientific efficacy |
