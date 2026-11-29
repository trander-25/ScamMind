# Data schemas

Machine snapshots ở [schemas/](../schemas/), sinh từ Pydantic bằng CLI export-schemas.
Paper không công bố một JSON Schema chuẩn hoàn chỉnh. Tất cả required/type/strictness dưới đây
là REPRODUCTION contracts dựa nguồn ghi rõ, không được gọi original schema đầy đủ.
Native models extra-allow để không làm mất fields; normalized/research models extra-forbid.

| Model / field | Type / required | Validation và nguồn |
| --- | --- | --- |
| NativeSample.conversation |nonblank str / required | ORIGINAL_CODE README `conversation`; nội dung repr-hidden |
| NativeSample.output |NativeOutput / required | ORIGINAL_CODE README shape; full archive UNVERIFIED |
| NativeSample.case |str/int/null / optional | Metadata giữ nguyên nếu có; không tự suy từ sample ID |
| NativeSample.source, vishing |str/null / optional | SOURCE metadata, không dùng vishing metadata thay output.label |
| NativeOutput.label |nonblank str / required | Giữ native spelling, mapping riêng |
| NativeOutput.next_utterance, rationale |str/null / optional native | Contract canonical kiểm tiếp, không discard raw extra fields |
| LawOrderSample.conversation |nonblank str / required | Actual 3public sample files |
| LawOrderSample.output |str/null / optional | FSC/detection string target; khác NativeOutput |
| LawOrderSample.intention |tuple[str]/null / optional | FII list; ít nhất output hoặc intention có mặt |
| LawOrderSample.case, file, time, source |str/null / optional | Actual varying metadata; không ép đủ để giả leakage verification |
| InstructionSample.sample_id |nonblank str / required | ADAPTER JSON key hoặc list index; unique within split |
| InstructionSample.case_id |str/null / optional | Distinct from sample_id |
| InstructionSample.split |train/dev/test/fixture / required | Caller declares source, không tự split |
| InstructionSample.conversation |nonblank str / required | Text retained in memory, not logged |
| InstructionSample.ground_truth |GroundTruth / required | Adapter canonical target |
| InstructionSample.origin |original_dataset/synthetic_fixture / required | Không gọi fixture là Google/author data |
| GroundTruth.label |scam/non_scam / required | ORIGINAL_PAPER Appendix B |
| GroundTruth.next_utterance, rationale |str/null | scam requires both nonblank;benign can have rationale Table 7 |
| Prediction.label |scam/non_scam / required | Table 8 |
| Prediction.next_utterance, rationale |str/null | scam both nonblank;non_scam forbids non-null extras Table 8 |
| TaskInput.conversation |shared Conversation / required | ADAPTER to shared contract; nonempty messages required |
| TaskInput.scenario |nonblank str/null / optional | CSIT S; omission recorded, no fabricated scenario |
| ParseOutcome |raw_text, parsed, prediction, error, transformations | raw excluded from dump; exactly prediction XOR error; adapter metadata |
| DefensiveAssessment |research_label, interpretation, reviewed_context | No continuation; refs are reviewed messages, not verified claim support |
| DefensiveAssessment.verification_required |true / default | ADAPTER always requires verification |
| DefensiveAssessment.payment_authorization |not_provided / default | No transaction approval |

Explicit aliases: `scam`,`vishing` → scam; `non_scam`,`non_vishing`,`non-scam` → non_scam;
trim/casefold accepted. Unknown labels invalid, not benign. Parser records transformations;
scam text containing “non_vishing” does not drive classification by substring.

## SBS

AnnotatedUtterance fields: nonblank `case_id`, strict integer `position≥0`, `speaker="scammer"`,
nonblank hidden `utterance`, strict integer `scenario_id∈[1,5]`, nonblank `intent_id`,
`taxonomy_version="appendix_e5"`. behavior_sequences validates unique(case_id, position), catalog
membership and intent prefix matching scenario. Catalog/version validation is algorithm-level,
not all encoded in standalone JSON Schema. No original raw SBS format falsely asserted.

## Judging, CSED và reports

JudgeInput required sample_id, field(next_utterance/rationale), reference, candidate; texts repr-hidden.
JudgeScore scalar finite0–1, sample_id/field, origin(MOCK_RESULT/saved_judge_result); HumanRating
strict integer1–7 plus sample_id/rater_id/field. Different scales are never equated automatically.

Participant: nonblank anonymous participant_id, condition(control/single_warning/scriptmind),
age_band(20-29/30-39/40-49/50-59), cohort(main/preliminary). StageMeasurement requires participant_id,
strict stage1–5 and all suspicion/anxiety/relevance/importance integers1–7. CognitiveExperiment
rejects unknown participant/duplicate participant/duplicate stage; complete/balanced check belongs
ANOVA, so descriptives can represent partial authorized observations without imputation.

CognitiveProtocol mirrors cognitive_experiment.yaml: source/provenance, status, counts, groups,
age_bands, stages, utterances, range, variables, scales, assignment, conditions, analysis/correction/software,
alpha, IRB/recruitment, missing randomization/bootstrap/raw measurements. Cross checks 98=90+8,
90=30×3, three unique groups, utterance range. Counts remain paper settings, not current recruitment.

ResearchReport carries result_origin, classification, judge_summary, defensive_assessment and explicit
structural-verification interpretation. TrainingConfiguration/research configuration documented
in [training](TRAINING.md)/[prompts](PROMPTS.md). JSON snapshots do not execute Pydantic model
validators: runtime validation is authoritative for cross-field constraints.
