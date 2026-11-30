# Demo copy clarity — 2026-11-30

Follow-up trên local develop sau [mobile refinement](MOBILE_DEMO_REFINEMENT.md), chưa commit/
push/deploy. Yêu cầu: viết dễ hiểu, bỏ hai nơi chọn trùng, giải thích đối tác/block và bỏ CTA
mô phỏng lặp cuối Home. Không thay Core/API contracts/payment policy hoặc chạy inference.

## Đã sửa

- Chỉ giữ `#sim-mobile-scenario` trên toolbar ở mọi kích thước; bỏ `#sim-scenarios` và renderer/
  CSS cards cũ. Sidebar chỉ giải thích tình huống, dữ liệu ví và hỗ trợ hiện tại.
- Chín nhãn VI/EN từ server fixtures được viết theo hành động: Đóng phí nhận việc, Trả tiền ăn ·
  hỏi nhanh, Ví đã chặn giao dịch, Chỉ chia sẻ vài tin nhắn, Chia sẻ cả đoạn hội thoại, Ví cảnh
  báo giao dịch, Trả tiền cho người quen, Giữ riêng lý do chuyển tiền, Tự tạo tình huống.
- `#sim-help` native details “Hiểu cách mô phỏng”: hover chuột mở preview, click giữ mở/đóng,
  keyboard/touch dùng summary, Escape đóng. Nội dung giải thích đối tác là ngân hàng/ví tích
  hợp ScamMind; ví demo đóng vai bên đó; block ngăn tiếp tục và AI không mở chặn. Nói rõ AI
  dùng dữ liệu ví và phần được chọn chia sẻ, không tự nhận hướng dẫn nhập vai.
- `#sim-known` chuyển từ một dòng ghép sang dl: số tiền, người nhận, lý do chuyển, trạng thái
  tại ví. Nhãn trạng thái và “ScamMind hỗ trợ thế nào?” dùng câu dễ hiểu, không ghi outcome/
  intervention/grounded cues trong copy giải thích.
- Warning UI dùng “Ví đã chặn” thay cho “Đối tác đã chặn”, chỉ dẫn liên hệ ngân hàng/ví qua
  kênh chính thức. Thay warning_message của fixture blocked tương ứng, giữ nguyên ý nghĩa.
- Home bỏ final-invitation và CSS thừa; giữ hero và hai lựa chọn trải nghiệm. Ba context cards
  dùng nhãn tiếng Việt/Anh thông thường, bỏ Cold-start và câu dẫn nguồn bằng chứng khó hiểu.

Nguồn tên: `apps/api/mock_partner_scenarios.json`, chỉ thay 9 name và 1 warning_message. So
sánh JSON với HEAD xác nhận IDs, input, flags, control/status, role, conversation và evidence
giữ nguyên. Nội dung hướng dẫn UI không được thêm vào model requests. Các file UI liên quan:
`apps/web/index.html`, `simulator.js`, `simulator.css`, `landing.css`.

## Kiểm tra thực sự đã làm

- Build cuối `node scripts/build_frontend.cjs`: đạt.
- Scoped ESLint `node scripts/frontend/node_modules/eslint/bin/eslint.js apps/web/simulator.js`: đạt.
- `git diff --check`: đạt. JSON comparison xác nhận chỉ copy hiển thị thay đổi.
- Static Chrome/Playwright authoring review tại 1440×1000, 390×844, 320×568, VI/EN: mỗi trang
  có một select, không cards selector cũ, không final-invitation; không pageerror hoặc document
  overflow chiều ngang. Hover help mở đúng; xem screenshot desktop/sidebar, mobile help và EN.
- Artifacts ignored: `local/mobile-demo/clarity-review.json`, `clarity-*.png`. Scenario GET được
  fixture hóa trong browser review, không gọi product API/SQL/LLM. Không fake AI verdict/runtime.
- Không chạy test suite, benchmark hoặc live smoke; không SSH/.env/deploy. Không đo lại tốc độ
  AI hoặc khẳng định usability đã được người dùng độc lập đánh giá. Đây là source/visual review.

Documentation hiện hành đã đồng bộ: frontend architecture/components/design system, Sandbox
architecture, demo guide, status/index, apps/web/AGENTS và single-file AI context. Các report
trước đó giữ số đo lịch sử; UI hiện tại không còn scenario cards được mô tả trong ảnh cũ.
