# Product integration — phân tích, chưa tích hợp

CASE interview bắt đầu từ **user báo cáo nghi scam** để thu intelligence cho nền tảng; ScamMind
hướng đến **bảo vệ user trước payment**. Vì vậy `is_user_scammed` của transcript báo cáo không
thể được đổi tên thành transaction risk hoặc permission to pay. Không sửa schema CASE hay
product pipeline trong Phase 1. Chưa có promotion ADR cho capability nào.

| Context mode tương lai | CASE có thể hỗ trợ | Phần cần thêm/kiểm chứng | Điều không được suy ra |
| --- | --- | --- | --- |
| Full Context | Schema-guided extraction, summary, source/MO hypotheses từ narrative có sẵn | Mapping schema/domain/temporal status; evidence and uncertainty; test transfer trước transaction | Binary scammed của sự kiện quá khứ = risk score cho giao dịch sắp tới |
| Partial Context | Generator hỏi clarifying questions theo success criteria | Chính sách hỏi gì/bao nhiêu, non-leading prompts, user burden/latency/safety và stopping rule | Bổ sung context do LLM tưởng tượng thành evidence |
| No Context | Interview pattern để hỏi mục đích/hoàn cảnh ban đầu | Consent, minimal-data policy, khả năng abstain/missing context và decision UX | Không có narrative = NOT_SCAM hoặc giao dịch an toàn |

## Candidate seams

GeneratorComponent/SafetyComponent/ExtractionComponent cho thay model/method; SessionRepository/
IntelligenceStore cho thay backend; schema-guided output và deterministic dispatch là candidates.
Giữ contracts research riêng, product adapter chịu map/mất thông tin. Ví dụ một CASE MO string
không có định nghĩa product ontology thì không tự đổi thành severity; summary không có source
span trong CASE subset thì không tự tạo EvidenceReference có vẻ verified.

Nếu cần schema khác, dùng adapter vào/ra `CaseIntelligence` hoặc extraction strategy mới với
public contract phù hợp, không thêm field risk/confidence vào original subset. Nếu cần skip
interview khi full context, đó là orchestration EXTENSION, không CASE flow được tái hiện nguyên gốc.

## Gate và bước tiếp theo

Định nghĩa task/timing/labels cho pre-transaction; thu dữ liệu hợp lệ và annotate; compare
baseline trong cùng split/budget; đo benefit/cost và safety. Sau đó mới ADR promotion, versioned
capability contract, ownership, failure/abstention semantics và migration/rollback.
Không import trực tiếp paper implementation từ `pipelines/scammind`; không sửa reusable packages
để phụ thuộc ngược CASE. Kết quả offline fixtures không đáp ứng evidence gate.
