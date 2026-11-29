# Data schema công bố và operational profile

Table I p.4 tự ghi **subset**; Fig.3 p.5 thêm FAKE_LOTTERY. Không có LOTTERY_FRAUD trong PDF.
Danh sách có `...`, nên không dùng closed Enum để giả vờ biết đầy đủ. `CaseIntelligence` nằm
riêng trong research package; không thêm risk/confidence fields hoặc đổi shared contracts.

| Field | Type | Required | Description / allowed values | Validation | Example | Source |
| --- | --- | --- | --- | --- | --- | --- |
| is_user_scammed | boolean | Yes | Agent xác định user có là victim; True/False | Strict bool là operational convention | true | Table I/Fig.3 |
| possible_scam_mo | categorical string, mở | Yes | NOT_SCAM, FAKE_LOAN, FAKE_JOBS, FAKE_ADS; Fig.3: FAKE_LOTTERY | NOT_SCAM chỉ khi boolean False; không áp chiều ngược chưa viết rõ | FAKE_LOTTERY | Table I/Fig.3 |
| scam_origin_surface | categorical string | No | Social/media messaging apps không liệt kê; OTHERS, NONE được viết rõ | Không invent app enum; null nội bộ/omit export là EXTENSION | OTHERS | Table I p.4 |
| conversation_summary | free-form text | Yes | Summary toàn interview, word limits không nêu số | Nonblank là convention; cap optional mặc định null | Synthetic: user reports a job registration fee | Table I/Fig.3 |

Ví dụ ngoài việc mô tả Fig.3 là synthetic. Fig.3 bỏ scam_origin_surface, không chứng minh
missing phải đổi thành NONE. Unknown MO strings được chấp nhận do enum chưa đầy đủ; không
coi chúng là Google enum đã xác nhận. `PublishedScamMO` chỉ là catalog values nhìn thấy.

## Cross-field và gaps

Table I nói NOT_SCAM **only when** boolean False, triển khai implication
`possible_scam_mo == NOT_SCAM => is_user_scammed == False`. Không viết biconditional; profile
không cấm False + MO khác. Điều đó không xác nhận combo đúng về nội dung; profile chặt hơn cần
decision riêng. Summary word cap, full surface/MO list, missing/extra policy không được công bố.

Profile chọn strings/frozen/extra-forbid/strict bool để kiểm tra subset. Extra fields full Google
schema sẽ bị reject, cần adapter/profile rõ ràng. Không tự bỏ field lạ. Null chỉ là convention
nội bộ cho optional surface, export bỏ null. Summary word cap nếu được cấu hình dùng whitespace
word count do dự án chọn, không phải Google tokenizer/word rule.

Machine schema: [case_intelligence.schema.json](../schemas/case_intelligence.schema.json),
sinh từ Pydantic và thêm `x-*` source/provenance/incompleteness; if/then biểu đạt NOT_SCAM rule.
Script export sinh thêm runtime/evaluation wrappers riêng, không là field CASE nguyên bản.

## Operational schemas — EXTENSION

SafetyAssessment verdict SAFE/HIGH_SEVERITY/CONTEXTUAL là labels dự án đặt cho policy tiers.
InterviewSession, ConversationTranscript, TurnDecision, ProcessingFailure, IntelligenceRecord
và evaluation records là envelopes, không thuộc Table I. Shared Conversation giữ roles/content
và technical IDs; LLM payload chỉ roles/content, không account/transaction/session metadata.
Không có PII redactor được chứng nhận; user có thể tự nhập PII nên Phase 1 chỉ chạy fixtures.
