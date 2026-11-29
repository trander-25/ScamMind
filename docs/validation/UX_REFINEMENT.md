# Responsive và tinh gọn demo — 30/11/2026

Phạm vi theo yêu cầu mới: giao diện và nội dung hướng dẫn tích hợp. Dùng cùng palette/font/artwork
của [saved HTML revision](SAVED_HTML_DESIGN_REVIEW.md), áp dụng hướng dẫn motion của skill
impeccable. Không sửa API, database, auth, provider, policy hoặc inference orchestration.

## Implementation

| Yêu cầu | Thay đổi thực tế |
| --- | --- |
| Hero vừa màn hình | Min-height theo 100svh trừ header, fluid typography, tablet portrait stack, short landscape rule |
| Navbar ổn định | Fixed header, body offset, scrollbar-gutter stable; cùng DOM trên bốn route |
| Nội dung xuất hiện khi cuộn | motion.js/CSS: IntersectionObserver một lần, rise/left/right/scale, nhóm delay; không scroll loop/library |
| Giảm chuyển động | Nội dung hiện đầy đủ, tắt transitions; print hiện cả nội dung chưa cuộn |
| History rõ ràng | Surface, border và radius; bỏ privacy dialog/entry, giữ ownership/delete/restore |
| Chọn tình huống nhanh | Một select ở mọi viewport; bỏ settings/guide/monitor; giữ bảy fixture và luồng AI thực |
| Mobile dễ theo dõi | Tình huống trước phone, assessment sau phone khi có kết quả |
| Bỏ thông tin kỹ thuật dư | Gỡ task timeline trong analysis, raw state và các banner giải thích lặp; giữ nhãn Ví demo |
| Developers phục vụ tích hợp | Vị trí trong luồng ngân hàng/ví, cURL theo contract hiện hành, copy code, SSE/status, decision mapping, lỗi |

integration.js chỉ sao chép code, không tự gọi API. Tài liệu dùng mode sandbox đúng API hiện có;
không trình bày như đã có connector ngân hàng, partner auth hoặc production payment execution.
Consent flags chỉ gửi sau đồng ý, owner token không đưa vào URL. Ví dụ dùng biến môi trường
placeholder, không chứa secret hoặc hội thoại thật. Các scenario là fixture đầu vào, không kết quả AI giả.

## Công việc xác minh thực sự

- Chạy `node scripts/build_frontend.cjs` thành công để tạo bản static native đang phục vụ.
- Chụp và xem Chrome screenshots bằng Playwright CLI tại 1440×900, 820×1180, 390×844,
  320×760 và 844×390, hero tiếng Việt/Anh; cuộn trang chủ và xem bốn route desktop/mobile.
- Có bản render reduced-motion, history drawer, chọn scenario; xem vị trí header khi cuộn/đổi route
  và copy feedback. Không nhấn gửi inference hoặc kiểm tra giao dịch.
- Sửa qua bản render: landscape thấp đẩy nút xuống và tình huống mobile nằm sau phone.
- Artifacts local: `local/ux-refinement/` (không commit): screenshots, observations và script authoring.
  Một lượt chụp bị dừng do selector trùng CTA/nav; đã thu hẹp selector và chụp lại.

Theo yêu cầu không chạy lại test: không unit/browser fixture suite, Ruff/mypy/ESLint/typecheck,
Lighthouse/axe, benchmark hoặc live AI. Screenshot review không chứng minh đầy đủ functional
regression hoặc production performance. Số đo/test trong báo cáo cũ áp dụng cho revision cũ.
Hai script UI fixture đã cập nhật selector theo scenario select, assessment và hai tab;
chưa chạy chúng nên chưa xác nhận regression của bản mới.
Chưa xác minh trên thiết bị di động thật hoặc public host. Nội dung được phép tăng chiều cao
khi zoom hoặc viewport cực thấp để luôn đọc được, không crop để ép một màn hình.
