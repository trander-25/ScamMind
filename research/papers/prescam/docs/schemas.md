# Schemas và validation

Source:schemas.py/ingestion.py/evaluation.py/training.py. JSON snapshots ở [schemas/](../schemas/)
được sinh từ Pydantic bằng CLI export-schemas. JSON Schema không thực thi hết cross-field validators;
runtime models là nguồn chuẩn. Paper không công bố một complete machine-readable JSON Schema.

## Ba representation tách biệt

| Layer | Fields / requiredness | Source |
| --- | --- | --- |
| NativeInstance |scam_id:str, scam_type:20-category enum, description:nonblank str, initial_contact:str/null, engagement:rounds, outcome:str/null, num_engagement_rounds:int≥0, scammed:0/1/null, scammed_reason:str/null |Actual public demo; extra fields preserved |
| PaperStructure |initial_contact, engagement, outcome |Appendix F output keys; all keys present, missing content null |
| CompositeInstance |PaperStructure +scam_category, original_narrative, scammed, scammed_reason |Task composite adapter, không gọi native names |
| ScamKillChain |version, report_id, scam_category, initial_contact, ordered normalized rounds, termination, provenance |Defensive normalized EXTENSION |

NativeInstance round count phải bằng list length. Native/composite category mapping explicit,
unknown native enum rejected; external reports category nullable/free text. `scammed` là success
annotation trong source, không được tự suy từ generated summary. Structuralization prompt không
trả success labels, normalized pipeline outcome giữ unknown nếu không có annotation.

PaperRound có đúng năm fields:scammer_action, scammer_action_verbatim, victim_action,
victim_action_verbatim, PTs. Bốn text fields nullable; PTs là tuple của chín exact names, không duplicate.
Deterministic paper-profile verifier yêu cầu grounded scammer summary/verbatim và nonempty PTs
cho từng engagement round. Empty engagement được giữ để hỗ trợ benign/insufficient context.
Không dùng type validator ép mọi hợp lệ transaction context phải chứa scam.

## Provenance và evidence

DataProvenance:dataset_id, source_url, source_version, source_kind, license, source_sha256,
privacy_status, privacy_review_id, usage_authorized, transformations. Source kinds official_demo,
official_supplement, official_dataset, external_related, independent, synthetic_fixture, benign tách rõ.
Supplement không tự mang nghĩa exact paper cohort. `reviewed_redacted` cần review ID;
`synthetic_sanitized` chỉ cho source_kind synthetic_fixture. SHA là source asset/fixture hash,
không chứng minh nội dung chính xác. Usage grant phải được caller kiểm, không tự suy từ download.

ScamReport giữ report_id, narrative, optional category và provenance. sanitize_report trả working copy,
hash source ID, ghi redaction operations; raw input không đổi. Working copy cần manual review dù
regex không tìm thấy pattern. Names/addresses/identifiers khác có thể còn sót; không claim de-identification hoàn tất.

EvidenceSpan dùng shared EvidenceReference với Unicode [start, end) offsets và exact quote.
Reference resolve against **working report** có ID/mode tương ứng, không dùng offsets của redacted
text cho raw original. Quote status observed; PTAction summary/labels là inferred. VictimResponse
có optional evidence; absence không tự sinh câu trả lời. Normalized rounds có positions1..N,
chronological array checked. Unknown information dùng nullable fields/KnowledgeStatus.UNKNOWN.

Deterministic source-order profile yêu cầu scammer quote rồi victim quote (nếu có),tiếp đến
round sau trong working narrative. Đây là EXTENSION bảo thủ,không suy timeline thực từ retrospective
report kể ngược. Nếu narrative không theo thứ tự,cần human review/profile riêng thay vì reorder source.

## Runtime và defensive contracts

PipelineResult tách accepted, not_multi_round, single_round, insufficient_information, invalid_output; parse error không
là NO/score0. ReflectionAudit giữ before/after hashes, changed fields, validation reports, selection
và `improvement:not_established`. Verifier chỉ kiểm structural/textual facts, semantic_correctness
luôn not_verified. LLM review không là human ground truth.

Binary NO chỉ có nghĩa không xác nhận usable multi-round interaction, không tự suy single-round.
`interaction_hint` là annotation EXTENSION do caller cung cấp cho single_round hoặc insufficient_information;
không có heuristic đoán từ độ dài. Malformed reports bị adapter/schema reject trước model calls.

ObservedPrefix chỉ chứa report_id, round_index và shared Conversation. PrefixExample thêm
total_rounds/label_binary để **evaluation metadata**, không truyền hai fields này vào model text.
ScoredPrefix.score nullable; missing/invalid outputs cần giữ coverage. TerminationPrediction gồm
status, score, model_id, reviewed refs và literal giải thích proximity≠scam/loss probability.
BoundaryResult selected cần index/confidence≥threshold; otherwise không selected index.

DefensiveForecast chỉ bounded risk categories, observed PT hypotheses, evidence refs, uncertainty,
verification_required và recommendation IDs. Không future dialogue/action sequence hoặc payment
authorization. Quy tắc mapping là EXTENSION, không trained original Task2 model.

## Dataset/evaluation/config models

DatasetManifest giữ source/version/license/date/checksum/count, original/normalized schemas,
preprocessing/privacy/restrictions. PsyScam adapter giữ native label dictionaries; safe literal parsing,
không eval. SMSObservation giữ native0/1 và interpretation legitimate/spam_or_scam, không scam ground truth.
Optional HF adapter chỉ local save_to_disk split, không Hub download hoặc remote code.

StoredActionCase/JudgeVerdict giữ gold/predicted actions và hit vectors; strict boolean lengths
phải khớp từng direction. PT labels canonical/unique, empty denominator báo null. HumanQualityRating
bốn strict integers0–2; SavedBERTScore cần model/run reference, không tự tính bằng fake judge.
RuntimeConfiguration fake-only; TrainingPlan/ModelPlan giữ source và missing seeds/parameters rõ.
Xem [experiments](experiments.md),[metrics](metrics.md) cho acceptance và limitations.
