# Luồng giao dịch và Mock Partner

ScamMind cung cấp phòng vệ nhận thức cho ứng dụng đối tác. Mock Partner trong bản demo sở hữu tài khoản, số dư, phí, nhãn người nhận, tín hiệu giao dịch, trạng thái rà soát và kết quả thực thi mô phỏng. Các dữ liệu này đến từ `apps/api/mock_partner_scenarios.json`. Không có cơ sở dữ liệu tài chính. Điện thoại là client của API, còn hội thoại dùng chung session, JointTurn, Safety Validation, DeepSeek và SQL với Trợ lý AI.

`DEMO_ENABLED=false` bỏ đăng ký `/v1/demo/*` và khởi tạo adapter. Tích hợp thật dùng `/v1/partner/entry`, `/v1/partner/sessions` và session API. Đối tác cung cấp ngữ cảnh đã kiểm chứng, giữ API key ở backend, quản lý consent và quyết định thanh toán cuối cùng. [ADR-0015](../decisions/0015-cognitive-defense-partner-boundary.md) · [API contract](../api/API_CONTRACT.md)

## Các trạng thái và chủ sở hữu

| Trạng thái | Nguồn | Ý nghĩa |
| --- | --- | --- |
| Receiver Risk | Fixture phía server | `green`, `yellow`, `red`, `unknown`. Dùng cho nhãn người nhận. |
| Transaction Risk | Fixture phía server | `normal`, `suspicious`, `high_risk`, `unknown`. Ví có thể rà soát giao dịch dù nhãn xanh. |
| Partner Payment Status | Mock Partner | `allowed`, `review_required`, `temporarily_held`, `blocked`. Cổng quyết định có nhận xác nhận thanh toán hay không. |
| Context Level | ScamMind Core | `LIMITED_CONTEXT`, `PARTIAL_CONTEXT`, `FULL_CONTEXT`. Mô tả thông tin người dùng đã cung cấp, độc lập với rủi ro và mức can thiệp. |
| Recommendation | ScamMind Core | `Decision.action` và hướng dẫn dựa trên bằng chứng. `PAUSE_AND_VERIFY` có thể khiến chính sách ví mô phỏng tạm hoãn bước cuối. |
| Outcome | Mock Partner | Thành công, thất bại, tạm hoãn, đã dừng hoặc bị chặn. Lưu kèm phiên AI nếu phiên có thể ghi thêm outcome. |

## State machine

```mermaid
stateDiagram-v2
    [*] --> TRANSFER_FORM: scenario prefills recipient and amount
    TRANSFER_FORM --> RECIPIENT_PICKER: change recipient
    RECIPIENT_PICKER --> TRANSFER_FORM: wallet or bank recipient
    TRANSFER_FORM --> TRANSFER_REVIEW: positive VND within demo balance
    TRANSFER_REVIEW --> TRANSFER_OUTCOME: confirm and partner records mock outcome
    TRANSFER_REVIEW --> QUICK_SCREEN: preventive policy
    TRANSFER_REVIEW --> PARTNER_WARNING: review, hold or block
    TRANSFER_REVIEW --> AI_PROCESSING: explicit request for guidance
    QUICK_SCREEN --> TRANSFER_OUTCOME: routine choice or allowed skip
    QUICK_SCREEN --> AI_PROCESSING: context needs clarification
    PARTNER_WARNING --> SECURITY_REVIEW: server offers mock review
    PARTNER_WARNING --> AI_PROCESSING: optional help
    PARTNER_WARNING --> TRANSFER_OUTCOME: user cancels
    SECURITY_REVIEW --> AUTHORIZATION_PENDING: server allows and no AI needed
    SECURITY_REVIEW --> DECISION: server allows and guidance exists
    AI_PROCESSING --> COGNITIVE_INTERVENTION: question and optional replies
    COGNITIVE_INTERVENTION --> AI_PROCESSING: reply, evidence, or decline
    AI_PROCESSING --> DECISION: advisory guidance
    AI_PROCESSING --> ERROR: failure or timeout
    ERROR --> AUTHORIZATION_PENDING: optional assistance ends with server approval
    DECISION --> SECURITY_REVIEW: partner control still pending
    DECISION --> AUTHORIZATION_PENDING: eligible to return to wallet
    AUTHORIZATION_PENDING --> TRANSFER_OUTCOME: explicit confirmation and partner result
```

Nhãn người nhận mở một bottom sheet chỉ đọc. Người dùng có thể tìm mẫu theo tên/mã rút gọn và chọn ví hoặc ngân hàng. Đổi người nhận hay số tiền buộc entry mới. Form nhập số nguyên VND dương và so tổng tiền với số dư mẫu. Thanh nút tách khỏi vùng cuộn. Hỗ trợ hiện tối đa ba câu trả lời từ API cùng ô tự nhập. Bước hỏi nhanh cố định có sáu mục đích và ô tự viết.

Danh sách hai cột ưu tiên sáu tình huống có tên và một câu mô tả. Các tình huống còn lại nằm dưới **Xem thêm tình huống**. Mobile dùng cùng danh sách trong dialog. Phần giải thích hiển thị vai người dùng, ba tín hiệu từ ví và bước ScamMind đang thực hiện. Với giao dịch thông thường, xác nhận ở màn xem lại là thao tác cuối. Với hold/review, ví mô phỏng trả kết quả rà soát từ fixture và người dùng phải xác nhận lại. Hard block giữ nguyên, kể cả sau hội thoại. Rà soát bảo mật trong demo dùng hướng dẫn ngắn và một thao tác lấy kết quả, không có PIN, OTP hoặc video.

## Bảo vệ trạng thái

Attempt token HMAC là tham chiếu tới một lần thử trong bộ nhớ của API worker. Server giữ fixture, số tiền, mục đích đã che dữ liệu, session ID, quyền thanh toán và terminal outcome. Một lần thử chỉ bind một phiên AI. Outcome yêu cầu owner token khi có phiên AI và sử dụng request ID ổn định cho việc ghi phiên. Replay cùng action nhận lại cùng outcome. Action khác sau khi chốt bị từ chối. Fast path không tạo phiên AI hoặc bản ghi tài chính. Việc xem nhãn, chọn mẫu và khôi phục trạng thái chỉ đọc không tạo inference.

Attempt hết hạn sau một giờ hoặc khi tiến trình restart, tối đa 4.096 lần thử chưa hết hạn trong một worker. Nếu thiếu attempt hoặc quyền thanh toán chưa xác minh được, UI yêu cầu làm lại. History có thể tiếp tục hiển thị outcome đã nhận. Nhiều worker và sổ giao dịch bền vững nằm ngoài phạm vi Mock Partner. Phiên AI vẫn dùng storage của ScamMind. Demo gửi consent flag khi người dùng chọn hỗ trợ, với `partner_consent=false`. Hội thoại mẫu chỉ được gửi khi người dùng chọn chia sẻ.

Lịch sử ví dùng namespace trình duyệt riêng. Simulator chuyển metadata phiên sandbox cũ từ
namespace dùng chung khi khởi tạo. Biên nhận nhanh chỉ lưu trên trình duyệt. Phiên có AI mở
lại bằng owner token. Mã outcome được lưu riêng với bằng chứng và hiển thị bằng nội dung VI/EN.

[Source audit, ma trận tình huống và phạm vi kiểm chứng](../validation/TRANSACTION_FLOW_AUDIT.md)
