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

Profile mới theo ADR-0014 bỏ nút Ghi lại sự việc; legacy data/URL giữ tương thích. Chat tiếp tục
sau advisory decision, có suggested_questions từ model trong cùng response. assessment.js
ủy quyền components.js render paragraph/bullet/emphasis bằng text nodes. Font local 400/600/700 và chat 16px/1,7 cho Việt/Anh.
Queue full giữ input và báo busy. Xem docs/validation/VPS_DEMO_REVIEW.md cho actual checks.

Xem [component, API, demo và kiểm tra](../../docs/architecture/FRONTEND.md) và
[design reference](../../design-reference/momo-techday-2026/DESIGN.md) và
[demo guide](../../docs/DEMO_GUIDE.md).

## UI toolkit và static build

Runtime tokens tại tokens.css; native primitives tại components.js/css. client.js là common entry,
Simulator scripts chỉ tải khi mở feature. Không có React/Tailwind runtime. Dev tools pin/lock
trong scripts/frontend: npm ci --prefix scripts/frontend --ignore-scripts, sau đó
node scripts/build_frontend.cjs. Launcher tự build nếu toolchain đã cài. FastAPI ưu tiên dist
khi startup, fallback source nếu chưa build; không sửa generated files. Build lại sau mỗi sửa UI.

[Design System](../../docs/frontend/DESIGN_SYSTEM.md) · [Components](../../docs/frontend/COMPONENTS.md) ·
[Performance](../../docs/frontend/PERFORMANCE.md) · [Actual review](../../docs/validation/UI_SYSTEM_REVIEW.md).

Visual revision mới nhất dựa trên HTML MoMo user cung cấp: Nunito display, conversation-glass
artwork riêng, pink/white/dark chapters và chat surfaces. Xem docs/validation/SAVED_HTML_DESIGN_REVIEW.md.
Không lấy font/logos/photos độc quyền từ nguồn vào runtime.
