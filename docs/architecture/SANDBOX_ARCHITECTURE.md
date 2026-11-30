# Transaction Simulator

## Ranh giới và policy

Ví demo là UI thanh toán hư cấu với số dư, người nhận và phí tổng hợp. Kết quả phân tích của ScamMind đến từ API. Action PAUSE_AND_VERIFY giữ quyền tiếp tục ở trạng thái tạm hoãn theo policy ví demo. Các action khác cho phép người dùng chọn tạm hoãn, hủy hoặc tiếp tục mô phỏng. Đây là quyết định local của đối tác demo.

```mermaid
stateDiagram-v2
    [*] --> WALLET_HOME
    WALLET_HOME --> SELECT_RECIPIENT
    SELECT_RECIPIENT --> TRANSFER_FORM
    TRANSFER_FORM --> TRANSFER_REVIEW
    TRANSFER_REVIEW --> AI_PROCESSING: configured trigger or user request
    TRANSFER_REVIEW --> TRANSFER_OUTCOME: user-triggered without check
    AI_PROCESSING --> COGNITIVE_INTERVENTION: active backend state
    AI_PROCESSING --> DECISION: completed backend state
    AI_PROCESSING --> ERROR: provider or network failure
    AI_PROCESSING --> RATE_LIMITED: HTTP 429
    COGNITIVE_INTERVENTION --> AI_PROCESSING: actual response submitted
    COGNITIVE_INTERVENTION --> EVIDENCE_UPLOAD: optional sharing
    EVIDENCE_UPLOAD --> AI_PROCESSING: share and reassess
    EVIDENCE_UPLOAD --> COGNITIVE_INTERVENTION: skip
    COGNITIVE_INTERVENTION --> DECISION: review recommendation
    DECISION --> TRANSFER_OUTCOME: demo partner decision
    ERROR --> COGNITIVE_INTERVENTION: recover completed request
    RATE_LIMITED --> TRANSFER_REVIEW: deliberate retry
    TRANSFER_OUTCOME --> WALLET_HOME: replay
```

Loading phản ánh request đang chạy. Assessment hiển thị kết quả API khi đã có; task timeline,
raw API state và Intelligence Monitor không còn trong UI. Backend state/contract giữ nguyên.
Chọn kịch bản qua một native select, không dialog Cấu hình. Mobile ưu tiên phone, sau đó tình huống
và assessment. PhoneFrame dùng chiều cao còn lại sau header/toolbar, content scroll bên trong;
ResizeObserver toolbar chỉ cập nhật CSS variable, không tác động trạng thái hoặc API.

## Fixture đầu vào

Nguồn duy nhất là `apps/web/simulator-scenarios.js`. Initial Context là mục tiêu dữ liệu fixture. Current Context do server xác định.

| ID | Initial Context dự kiến | Trigger | Giao dịch và mục tiêu nhập vai |
| --- | --- | --- | --- |
| cold | Limited | preventive | 3 triệu, người nhận mới, purpose trống, chưa gửi hội thoại. Story tuyển dụng nằm ngoài input đầu tiên. |
| partial | Partial | user_triggered | 2,5 triệu và đoạn yêu cầu chuyển trước. |
| full | Full | user_triggered | 3 triệu, purpose đóng phí nhận việc, hội thoại liên quan. |
| risk | Limited | risk_triggered | 15 triệu, anomaly và mandatory warning từ ví demo. |
| legitimate | Full | preventive | 1,8 triệu, hàng đã nhận, đối chiếu hóa đơn, recipient known. |
| insufficient | Limited | user_triggered | 2 triệu, quyền từ chối và kết thúc. |
| custom | Limited mặc định | user_triggered mặc định | Nhập amount/purpose trong phone, bổ sung hội thoại khi được hỏi; các cờ khác giữ mặc định fixture. |

Từ Wallet Home đến Transfer Review chỉ thao tác UI. Khi xác nhận kiểm tra, session mở qua POST /v1/sessions rồi gửi POST /messages. Cả hai dùng Prefer respond-async, nhận 202 và theo dõi GET request status. Engine chạy trong tracked task; kết quả được hiển thị trước final SQL save. Client tiếp tục theo dõi persistence ở nền và báo lỗi đồng bộ nếu có. Hội thoại fixture chỉ gửi nếu checkbox cho phép được chọn. Mẫu trả lời điền ô input, người dùng nhấn gửi mới thực hiện request. Mẫu evidence cũng áp dụng cùng cơ chế.

Sandbox mở công khai ở cả development và production. Tạo phiên trả owner token dùng cho mọi lần đọc, ghi và xóa. Hai trải nghiệm dùng chung quota theo visitor cookie, IP và ngân sách AI toàn hệ thống. Đổi scenario hoặc tạo session mới vẫn chịu các giới hạn này. UI hiển thị Retry-After khi API cung cấp.

## Giới hạn

- Ảnh chưa đi qua OCR. Hỗ trợ paste text.
- Token usage chưa có trong API session; UI không đưa ra số đo thay thế.
- Một số event như context assessed hoặc policy applied chưa có task event riêng.
- Context coverage và risk đều là output/phương pháp hiện có, cần kiểm chứng độc lập.
- Outcome của ví demo lưu dưới metadata của trình duyệt. Session AI vẫn tuân theo trạng thái server.
- Scenario và cấu hình đang chọn trước khi có session nằm trong bộ nhớ tab. Refresh trước khi gửi trở về mặc định hoặc deep link. Sau khi có session, refresh đọc lại state.
- Reload phiên có pending request tự theo dõi GET đến khi có kết quả, không gọi lại inference. Cache/task chạy một worker; crash có thể mất dữ liệu chưa commit. SQL claim/checkpoint/budget vẫn nằm trước paid call. [ADR-0012](../decisions/0012-interactive-background-persistence.md)

[Demo guide](../DEMO_GUIDE.md) · [API](../api/API_CONTRACT.md)

Theo ADR-0013, shared client nhận text qua authenticated SSE khi AI đang sinh, final result qua
done. JSON/poll là fallback. Runtime mặc định một joint inference cho response/intelligence;
policy vẫn nằm trong code. Ô hội thoại nhận tối đa 64.000 ký tự và cùng application byte cap.
Giới hạn memory 60/visitor/session và 600/IP mutations/phút; AI budget vẫn SQL.

## ADR-0014 chat/admission

State.status chỉ completed khi end/decline/turn cap; advisory completion ở decision.terminal.
Simulator chuyển DECISION theo field này và vẫn giữ partner pause policy. suggested_questions
lấy từ model, shared renderer dùng paragraph/bullets/emphasis bằng DOM an toàn. Queue busy giữ
input, trả thông báo rõ và không tự retry POST. Không đổi payment simulation thành giao dịch thật.
