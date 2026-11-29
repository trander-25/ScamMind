# Future integration opportunities — chưa triển khai

Giữ SCRIPTMIND độc lập; không import hoặc gọi CASE/product pipeline. Shared boundary hiện có
là Conversation, ModelRequest/Configuration, LLMProvider và EvidenceReference. DefensiveAssessment
là paper-owned ADAPTER, không promote thành shared FraudAssessment khi thiếu evaluation/ADR.

| Nguồn → đích tương lai | Mapping dự kiến | Semantic loss / prerequisites |
| --- | --- | --- |
| CASE collected transcript → CSIT | Context messages với IDs, roles, consent/provenance | CASE là retrospective reporting; CSIT giả định progressing conversation. Không đảo thời gian hoặc coi mô tả report như ongoing scam |
| CASE structured intelligence → scenario hints | Chỉ mapped verified fields, không tự tạo context | CASE MO taxonomy khác E.5;lossy mapping, missing chronology, PII/rights handling |
| CSIT → defensive review | Label, rationale, reviewed refs qua adapter hiện có | No continuation, not calibrated risk, not verified grounding, not payment authority |
| APP domain → intervention research | Fast/irreversible payment timing là requirement context | Policy briefing không data/model;ngưỡng friction/protection cần riêng evaluation |
| Future early-detection/multimodal papers | Common observation provenance/coverage + adapters | Timestamp/modalities, mapping versions, label-space differences;no direct paper imports |

Research package có thể cung cấp dataset loading, intent representation, context classification,
evaluation/cognitive/statistical utilities. Chưa có evidence_based_reasoning đã verified hoặc
production fraud detection. Registry mô tả research-only capabilities, không chứng nhận reusable
product capability. Promotion cần behavior contract ổn định, dataset/model rights, quality/privacy
evidence và ADR chấp nhận; không di chuyển vào packages/capabilities chỉ vì tests passed.

Full Context có thể evaluate contextual reasoning; Partial Context cần missingness/uncertainty;
No Context cần request observation hoặc policy fallback riêng. Trước giao dịch phải phân biệt
untrusted model guess với account signals và enforcement authority. Không áp output label để
auto-block payment hoặc coi non_scam là allow. Reporting interview vs pretransaction protection
có objective/timing/ground truth khác nhau; thử nghiệm mới mới kiểm chứng được transferability.
