# Product refocus 2026-11-30

Bốn tab: Trang chủ / Kiểm tra an toàn / Mô phỏng giao dịch / Tích hợp, VI/EN.
Simulator fetch server fixtures, đi qua /v1/demo/entry + signed receipt rồi /v1/demo/sessions
khi user consent. Không dựng verdict/AI pipeline local, không gửi role/story/sample answer
tự động. Payment outcome phải qua server Mock Partner guard. Personal consent checkbox trước
phiên đầu, history giữ owner token; không nhầm consent report với consent xử lý.
Theo master hiện tại chỉ build/source checking/static screenshots; không suite/API/SQL/LLM run.
Style authority/tokens/artwork và native architecture bên dưới vẫn áp dụng.


# Frontend implementation rules

Đọc docs/frontend/DESIGN_SYSTEM.md, COMPONENTS.md, PERFORMANCE.md và docs/architecture/FRONTEND.md
trước khi sửa. Runtime là HTML/CSS/JavaScript cùng origin; không tự chuyển sang React/Tailwind.
Palette/type/spacing/motion lấy từ tokens.css. Controls/renderer dùng ScamMindUI và components.css.
Feature state/API contracts không đặt trong primitives. Không thêm override stylesheet thay cho
sửa component sở hữu rule. Chỉ trích xuất component có use case thực.

client.js là common entry; Simulator là lazy feature. Giữ source không phụ thuộc build để có
fallback native. Nếu apps/web/dist tồn tại, runtime phục vụ build đã tạo lúc khởi động: sửa source
phải chạy node scripts/build_frontend.cjs. Không sửa/commit dist, node_modules hoặc local reports.
Không lazy main content/LCP. Icon chọn từ sprite, giữ upstream license; không icon font/full library.

Build, ESLint, JSDoc typecheck components.js, targeted Playwright fixture checks và audit khi
ảnh hưởng tải trang. Kiểm 1440/820/390/320, reduced-motion, keyboard, i18n, long content, empty/error.
Không gọi inference thật chỉ để kiểm tra giao diện. Giữ API/database/auth/business logic hiện có.
