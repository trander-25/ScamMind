Ví demo có lịch sử riêng trên desktop và mobile. Biên nhận hiển thị theo ngôn ngữ giao diện,
kể cả với outcome JSON từ phiên cũ. Đã xác minh trên Chrome local và kiểm tra bốn test
interactive cùng flow outcome cô lập dùng SQLite, không gọi DeepSeek.

Luồng giao dịch mô phỏng đã tách nhãn người nhận, rủi ro giao dịch và quyền do ví cấp.
Mock Partner có rà soát, tạm giữ, chặn và biên nhận idempotent. Đã build và xem bản preview
Chrome tại năm kích thước với fixture cục bộ. Các luồng AI dùng response mẫu để kiểm giao diện.
[Báo cáo audit](validation/TRANSACTION_FLOW_AUDIT.md)

Ví demo mobile đã gộp thanh điều khiển, vào thẳng màn số tiền và thêm biên nhận kết quả. Kiểm tra 5 kích thước và trạng thái qua API demo local. [Rà soát](validation/DEMO_WALLET_FLOW.md#mobile-và-màn-kết-quả).

Ví demo local đã dùng ba màn giao dịch với dock hành động, ba trạng thái ví và bộ chọn tình huống hai cột. Luồng vàng/đỏ đã kiểm tra controller thực tại localhost. [Kiểm tra giao diện](validation/DEMO_WALLET_FLOW.md).

Motion/spacing follow-up implemented: ambient nền nhẹ, glint/icon hover, nới khoảng cách
section và comparison/Experience; palette trắng–hồng dịu hơn. Build + visual4 kích thước và
reduced-motion; không test suite/inference/SQL/VPS mới.
[Actual review](validation/MOTION_AND_SPACING_REFINEMENT.md). Chưa push/deploy.

Landing chapter polish implemented: căn thẳng ba hàng Outside/Inside/ScamMind; chapter
responsibility nền trắng/hồng nhẹ, hai vùng cùng tông và list ngắn. Build + visual VI/EN tại4 widths,
không test suite/live inference. [Review](validation/LANDING_CHAPTER_REFINEMENT.md). Chưa push/deploy.

Personal assessment sidebar đã implement: desktop history trái/chat giữa/đánh giá bên phải;
<=68rem assessment qua dialog. Bỏ accordion evidence, chia nhóm nội dung và dịch nhãn nguồn. Build/ESLint,
static screenshots 5 viewports; /protect local8080 HTTP200 phục vụ markup mới.
[Review](validation/ASSESSMENT_SIDEBAR.md). Chưa push/deploy.

UI copy follow-up implemented: một selector, tên tình huống dễ hiểu VI/EN, giải thích
hover/click/touch, wallet facts từng dòng, bỏ CTA cuối Home bị trùng. Chỉ build/scoped lint và
static screenshot review 1440/390/320, không live/test suite mới.
[Chi tiết](validation/DEMO_COPY_CLARITY.md).

# Current local UI refinement — 2026-11-30

Implemented: Personal gửi trực tiếp, Simulator bỏ consent screen; API consent flag giữ nguyên,
new demo partner_consent=false. Integration ưu tiên B2B2C/ownership, technical details thu gọn;
footer brand/Experience/Partners. Chat/phone vừa visible viewport, sidebar mobile qua dialog.
Build/ESLint và static browser review 11 kích thước đạt, không tràn ngang hoặc composer/phone
ra khỏi viewport trong các states đã xem. Chưa kiểm physical keyboard/Safari thật; không live
API/SQL/AI mới. Chưa commit/push/deploy; live main vẫn 7eaa876.
[Evidence và giới hạn](validation/MOBILE_DEMO_REFINEMENT.md).

# Current native deployment — 2026-11-30

https://scammind.pacevant.live đang hoạt động, main clone trên VPS, one-worker systemd/user
scammind/Nginx/HTTPS. Real SQL TLS/runtime role + DeepSeek inference + SSE + persistence verified.
28 HTTP checks và8 browser checks nhỏ đạt;4 attempts mới tổng cộng (gồm một browser collector retry),
không full suite/load/quality benchmark. PaceVant cũ inactive/disabled/HTTP410, source giữ lại.
[Actual deployment report](validation/VPS_DEPLOYMENT_2026-11-30.md). Push không auto-deploy;
develop→main khi user yêu cầu push, VPS pull/restart chỉ khi user yêu cầu deploy.
Các đoạn “chưa runtime/deploy” bên dưới là lịch sử refocus trước authorization mới.


# Current refocus status — 2026-11-30

Implemented in source theo ADR-0015: three-layer B2B2C boundary; zero-LLM entry; server Mock
Partner signed context/outcome guard; authenticated partner routes (disabled until configured);
policy v2 không nâng risk từ context thiếu/routine alone; grounded CognitiveContext; prompt
interventions/final reconciliation; two surfaces one Core; explicit consent; UI/judge flows.
Không thêm financial tables hoặc inference calls. Không thay `.env`, key/model/DSN, branch/push.

Lint và mypy 8 changed Python files đạt, frontend build đạt; static authoring screenshots đã xem.
Không test suite/API/SQL/paid inference. Runtime và quality acceptance pending, chưa production-ready
certification. [Chi tiết](validation/COGNITIVE_DEFENSE_REVIEW.md). Các kết quả cũ bên dưới là lịch sử.


# ScamMind product status

Landing refinement từ hai ảnh quét: Lora italic cho hai heading, chapter/CTA composition và
pointer checkbox/link motif bounded8 nodes. Giữ các route/phone/backend, không thêm paper content.
Build/screenshot normal/reduced và Việt–Anh; không test/inference. [Chi tiết](validation/REFERENCE_REFINEMENT.md).

Product surface: hero dùng ảnh ribbon gốc, gỡ research chapter và manual motion control;
phone tự fit viewport, nội dung cuộn bên trong. Đã build/xem screenshots, không test/inference.
Backend không thay đổi hoặc khởi động lại trong lượt này. [Chi tiết](validation/PRODUCT_SURFACE.md).

Đợt Landing motion trước: ambient/pointer, hover cards/icons/buttons và control chữ
(control nay đã gỡ), bỏ icon video. Chỉ build/screenshot, không test/inference. Native startup gặp SQL
timeout; visual xem bằng static preview, không thay backend. [Chi tiết](validation/LANDING_MOTION.md).

Responsive/UX refinement: viewport hero, fixed navbar, scroll reveals một lần, history có khung,
Simulator một select, bỏ settings/monitor/privacy/task timeline, Developers thành integration guide.
Build và visual review native đã thực hiện; không retest/live AI. [Phạm vi](validation/UX_REFINEMENT.md).

Saved-HTML visual revision: đối chiếu HTML MoMo do user cung cấp, cập nhật palette/display font,
key visual riêng, Landing và chat. Đã build và xem bản render desktop/tablet/mobile/English.
Không retest hoặc gọi AI inference; metrics cũ không đại diện bản visual mới.
[Current visual source/scope](validation/SAVED_HTML_DESIGN_REVIEW.md).

UI update 30/11/2026: central tokens, native reusable components, Lucide subset, CSS consolidation,
esbuild static build và lazy Simulator đã implement. Common JS khoảng 13,5KB gzip; lab trước lượt visual polish cuối
Lighthouse Performance 99–100, Accessibility/Best Practices/SEO 100 cho bốn route ở mobile/desktop.
47 targeted Python tests pass; browser fixtures 7 scenarios/4 viewports pass. Không gọi AI trong
đợt UI. Sau yêu cầu mới đã polish controls và không chạy lại test; số đo là bản trước polish. Đây là lab numbers, chưa có field INP hoặc thiết bị cấu hình thấp thật.
[Frontend review](validation/UI_SYSTEM_REVIEW.md) · [Design system](frontend/DESIGN_SYSTEM.md).

Cập nhật mới nhất trên develop theo [ADR-0014](decisions/0014-vps-cache-and-chat-experience.md):
main snapshot 24cbf7b đã push, cache/pool/queue có giới hạn cho VPS 2 vCPU/3 GB. Atomic
claim+checkpoint, prompt/schema cache, structured follow-up memory, adaptive suggested_questions,
rich text an toàn, chat
tiếp tục sau advisory và nút report đã bỏ. 46 targeted tests pass gần nhất, live small evaluation
và 2-turn browser thật có audit. Browser single-turn đã đo text đầu 5,847s, toàn lượt 10,726s.
[VPS review](validation/VPS_DEMO_REVIEW.md) ghi failures/rechecks, metrics proxy và limitations.
Hosting thật chưa deploy; VPS dự kiến Việt Nam/Singapore, nên đặt PostgreSQL gần VPS.


Frontend có bốn route, landing giải thích sản phẩm, Trợ lý AI cùng assessment panel, Phone Simulator với bảy fixture đầu vào, Intelligence Monitor và Developers portal. [Demo guide](DEMO_GUIDE.md) · [Frontend](architecture/FRONTEND.md) · [Kiểm tra](validation/JUDGE_EXPERIENCE_REVIEW.md)

Sandbox mở công khai, dùng chung rate limits và ngân sách AI với Trợ lý AI. Đã bỏ bước nhập
mã truy cập cùng hướng dẫn phím tắt ở composer.

Interactive processing đã implement theo [ADR-0012](decisions/0012-interactive-background-persistence.md).
Một ô chat thay vùng nhập thông tin tùy chọn. Tin nhắn và lịch sử tạm xuất hiện ngay; phiên và
turn dùng 202 với tracked task, kết quả AI hiển thị trước final save, pending request được theo
dõi lại sau reload. Owner token, replay, retention và SQL quota giữ nguyên. Cache/task yêu cầu
một worker; forced kill có thể mất dữ liệu chưa commit, chưa có durable queue. SQL create,
claim/checkpoint/budget vẫn phải hoàn tất trước inference.

Validation cho thay đổi interactive gồm 27 targeted tests pass, 4 interactive tests recheck pass,
Ruff/format/mypy pass, browser fixtures ở bốn viewport và smoke PostgreSQL xác nhận final save.
Lần interactive trước không phát sinh live inference. [Bằng chứng](validation/JUDGE_EXPERIENCE_REVIEW.md)

Cập nhật mới nhất theo [ADR-0013](decisions/0013-joint-streaming-long-context.md) dùng joint mode
một inference, SSE text, audited output adapter, input tối đa 64.000 ký tự/field, byte cap 256KiB,
body 512KiB và memory rate limits 60/visitor/session, 600/IP/phút. Usage settlement/final save
chạy nền; money/concurrency guards vẫn SQL. Redactor email đã giới hạn regex cho chuỗi dài.
35 targeted tests pass. Năm tình huống synthetic benchmark-informed đã kiểm tra bằng API thật,
gồm context 9.509 ký tự, benign, injection và giả danh điều tra. Có ghi fail/fix/recheck, không
claim benchmark accuracy. Browser thực đo text đầu 6,682s, hoàn tất 12,249s. Tổng 12 calls mới
đã dùng trong đợt mở rộng; không tự chạy thêm live validation.
[Kết quả và giới hạn](validation/LATENCY_AND_CONTEXT_REVIEW.md)

Ngày 2026-11-29. Product runtime đã harden và kiểm tra native. Public production release còn hosting/TLS/backup/latency verification. Xem validation/PRODUCTION_READINESS_REVIEW.md.

Đã có API-first monolith, hai trách nhiệm Intelligence/Defense (joint inference mặc định), shared provider adapter, evidence grounding,
deterministic policy, context modes, session snapshot persistence, ownership, revisions, replay
protection, deletion, durable usage reservation/counters, same-origin Personal/Sandbox UI,
OpenAPI và native service/proxy templates. Database thực tế đã provision với runtime credentials riêng.

Đã thực sự chạy targeted offline tests, Ruff, mypy, PostgreSQL provisioning/read/persistence smoke,
và 28 inference attempts ở đợt hardening ban đầu. Key đầu có 4 auth failures; 24 provider calls hoàn tất với key mới.
Live HTTP recheck xác minh legitimate FULL_CONTEXT/terminal và injection PAUSE_AND_VERIFY.
Chi tiết kết quả, rejection ban đầu và accounting tại validation/PRODUCTION_READINESS_REVIEW.md.

Còn thiếu screenshot OCR/vision, toàn bộ taxonomy normalization, independent verification source,
evidence conflict normalization mạnh hơn và hosting/TLS/backup verification. SQL global concurrency lease,
visitor/IP limits, physical purge, interrupted request recovery, frontend reload và browser lifecycle
đã implement với targeted checks. Response cũ 22–28 giây; streaming profile mới được ghi riêng
trong review mới nhất, vẫn cần đo lại trên deployment host.
Current frontend là native web, chưa có Next.js/TypeScript build. Không có trained progression model,
alignment score hoặc calibrated risk probability. Research reproduction packages giữ trạng thái riêng.

Tài liệu liên quan nằm tại architecture/SYSTEM_ARCHITECTURE, API_CONTRACT, DATABASE_SCHEMA,
DEEPSEEK_CONFIGURATION, SECURITY_MODEL, LOCAL_SETUP và validation/SMOKE_TEST_RESULTS.
