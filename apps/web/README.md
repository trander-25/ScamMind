# Product web

ScamMind dùng HTML/CSS/JavaScript cùng origin. Chạy native bằng `./scripts/start_product.ps1`.
Bốn tab mở Trang chủ, Trợ lý AI, Mô phỏng giao dịch và Developers. Phone Simulator quản lý
luồng ví demo với fixture đầu vào. Hai trải nghiệm dùng chung api-client.js và assessment.js.
Hội thoại và phân tích đọc từ máy chủ. Khách có thể dùng Sandbox ngay, cùng rate limits
và ngân sách AI với Trợ lý AI. Các phiên có owner token riêng.

Personal chỉ có một ô chat, hiển thị tin nhắn/lịch sử tạm ngay khi gửi. Shared API client dùng
Prefer respond-async, nhận phiên qua 202 và GET SSE text/done trước final database save.
JSON/poll là fallback. Joint mode một call là mặc định; ô nhập tối đa 64.000 ký tự.
Reload pending request tiếp tục theo dõi trạng thái, không gọi lại model. Persistence lỗi có
thông báo riêng. Backend cache/task hiện chỉ hỗ trợ một native worker, xem ADR-0012.

Xem [component, API, demo và kiểm tra](../../docs/architecture/FRONTEND.md) và
[design reference](../../design-reference/momo-techday-2026/DESIGN.md) và
[demo guide](../../docs/DEMO_GUIDE.md).
