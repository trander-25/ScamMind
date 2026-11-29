# Data contracts

PreScam giữ native/composite/normalized schemas cục bộ,versioned PT labels,evidence/audit và
defensiveforecast riêng;không mở rộng shared risk/payment contracts. Native demo fields và
schema tổng hợp được map explicit. [Details](../../research/papers/prescam/docs/schemas.md).

## Bối cảnh và quyết định

Chỉ chuẩn hóa các đối tượng đã có nhu cầu dùng ngay cho hội thoại và provider boundary.
Pydantic v2 là nguồn chuẩn cho runtime validation và JSON Schema. Không có cognitive schema,
scam taxonomy, risk score, transaction schema hoặc product API contract trong Phase 0.

Phase 1 thêm schema CASE **cục bộ** tại research/papers/01_case, giữ subset/enums chưa đầy đủ và
operational wrappers riêng. Không đổi sáu shared contracts hoặc chuẩn hóa toàn product taxonomy.

SCRIPTMIND cũng giữ native/instruction/Prediction/SBS/CSED models cục bộ. GroundTruth benign
có thể có rationale, Prediction theo Table 8 chỉ label; normalization adapter xử lý khác biệt
nhãn code/paper. DefensiveAssessment chỉ xuất research label/rationale/reviewed refs, yêu cầu
verification và không có payment authorization. Đây không là shared fraud/risk contract.
[Schema details](../../research/papers/scriptmind/docs/DATA_SCHEMA.md), ADR-0006.
Xem [CASE data schema](../../research/papers/01_case/docs/DATA_SCHEMA.md) khi sửa research extraction.

## Public contracts đã implement

| Contract | Fields và validation chính |
| --- | --- |
| ConversationMessage | `message_id` nonblank, `role` system/user/assistant, `content` nonblank giữ nguyên text; `created_at` optional và phải có timezone |
| Conversation | `conversation_id` nonblank, `messages` tuple có thể rỗng; không trùng `message_id` trong conversation |
| EvidenceReference | `conversation_id`, `message_id`; cặp `start_char`/`end_char` optional, integer strict, `0 <= start < end` |
| ModelConfiguration | `provider_id`, `model_id` nonblank; `temperature` optional hữu hạn trong [0, 2]; `max_output_tokens` optional positive integer strict |
| ModelRequest | `request_id`, ít nhất một message và `configuration` đã validate |
| ModelResponse | `request_id`, `provider_id`, `model_id`, `content` string; cho phép response rỗng vì đây là transport contract |

Identifier được strip whitespace; content không bị strip để không làm sai evidence offsets.
Temperature range là quyết định trung lập hiện tại, **không phải** bảo đảm mọi vendor chấp nhận
mọi giá trị. Adapter thật phải kiểm tra thêm constraints/capabilities của vendor và từ chối
tham số không hỗ trợ thay vì âm thầm bỏ qua. Không có default model ID trong business code.

Evidence spans dùng Python Unicode code points và khoảng `[start_char, end_char)`, không phải
byte, UTF-16 unit hoặc grapheme. `resolve(conversation)` kiểm tra ID, message tồn tại và bounds;
validation một reference độc lập không thể kiểm tra nội dung chưa được truyền vào. Nếu không
có span, tham chiếu toàn message. Cần giữ nguyên text gốc và policy conversion cho client khác.

## Validation và compatibility

Các contract dùng `extra='forbid'`, `frozen=True`, `validate_default=True` và typed nested models.
Tuple tránh mutation danh sách messages. Các numeric constraint quan trọng là strict; cấu hình
không phải global strict mode để JSON array vẫn nạp được thành tuple khi round-trip.
Không dùng dictionary metadata tùy ý để che schema chưa thiết kế. Mở rộng bằng field có nghĩa
và version/migration review khi có caller; không tự thêm unknown fields hoặc sửa public surface.

JSON Schema sinh bằng `model_json_schema()` hoặc `scripts/export_schemas.py`; một số ràng buộc
chéo field (unique message ID, cặp offsets, resolve theo text) nằm trong Python validators và
không được JSON Schema diễn đạt đầy đủ. Consumer ngoài Python phải tuân thủ các quy tắc này.
Hiện chưa phát hành schema version cho external API; package version là 0.1.0. Breaking change
cần ADR, tests/callers cập nhật và tài liệu migration trước khi có external consumers.

## Mở rộng và nguồn kỹ thuật

Tool calls, multimodal content, usage/cost và vendor extensions chỉ thêm khi có use case. Không
coi giới hạn ba roles hiện tại là chuẩn đầy đủ của mọi vendor.
Tham chiếu chính thức: [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/) và
[JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/).
