Personal assessment layout: desktop history trái, chat giữa, assessment trực tiếp bên phải.
<=68rem assessment qua analysis dialog; <=42rem history drawer. Shared render
assessment.js dùng sections/list, evidence inline, không details/summary. Không thay API/quyền.

Simulator refinement: #sim-scenario-options là một radio grid hai cột. Mobile đưa cùng sidebar
vào dialog. Màn đầu gắn người nhận từ tình huống với form số tiền, REVIEW giữ xác nhận rõ.
Wallet screens có action dock ngoài vùng cuộn. Biên nhận và cảnh báo dùng trạng thái từ API.
Receiver Risk, Transaction Risk và Partner Payment Status độc lập. Nhãn xanh/vàng/đỏ từ
receiver_risk. payment-review và payment-outcome kiểm quyền tại Mock Partner.
Quick screen có sáu mục đích và ô tự viết. ScamMind dùng tối đa ba quick_replies thật khi có.

# Product refocus 2026-11-30

Bốn tab: Trang chủ / Kiểm tra an toàn / Mô phỏng giao dịch / Tích hợp, VI/EN.
Simulator fetch server fixtures, đi qua /v1/demo/entry + signed receipt rồi /v1/demo/sessions
khi user yêu cầu kiểm tra và entry cần AI. Không dựng verdict/AI pipeline local, không gửi
role/story/sample answer tự động. Payment outcome phải qua server Mock Partner guard. Không
checkbox/notice consent hoặc AI_CONSENT screen trong demo; client gửi consent=true khi tạo
phiên, partner_consent=false. Không coi flag là informed consent. History giữ owner token.
Chat/Simulator fit visual viewport; dài thì scroll nội bộ, mobile Situation dialog dùng cùng
sidebar node. Header compact <=55rem; dưới460px visible height thu còn một hàng. Integration
ưu tiên B2B2C, API examples trong details; footer chỉ hiện trên Home/Integration. Review:
docs/validation/MOBILE_DEMO_REFINEMENT.md. Không tự push/deploy thay đổi giao diện.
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
