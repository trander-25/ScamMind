# Current product surface — 2026-11-30

Giữ native shell/tokens/artwork/motion, theo master refocus và ADR-0015. Home lần lượt: hero
bảo vệ quyết định, problem APP ngoài app, partner/Core contribution, context cards, cognitive
loop5 bước, hai experiences và CTA. Không research/production metrics. Các context levels không
là mục tiêu bắt buộc. Personal consent checkbox trước session đầu, reset ở New session;
assessment details mở khi cần, chat message luôn mang hướng dẫn chính. Enter gửi/IME giữ nguyên.

Simulator9 scenarios: cards bên phải desktop, select mobile; phone recipient/amount/review,
zero-LLM quick screen, partner warning, consent, adaptive interview/evidence, explanation,
decision, server-confirmed mock outcome. No hidden story to model. Draft stream không quyết
định payment. Integration page mô tả thay Mock Partner bằng real partner, server-only key và
entry/session/message contracts. API additions có trong API_CONTRACT, không fake engine local.

Chỉ build/source review/static screenshots revision này; preview fixtures để xem entry layout,
không AI verdict và không xác minh backend. Chi tiết COGNITIVE_DEFENSE_REVIEW.
Phần responsive refinement cũ cuối tài liệu là lịch sử; selector/policy mới theo ADR-0015.


# Frontend ScamMind dành cho giám khảo

## Entry points và tổ chức

FastAPI phục vụ cùng một HTML tại `/`, `/protect`, `/sandbox` và `/developers`. Bốn mục navigation tương ứng Trang chủ, Kiểm tra an toàn, Mô phỏng giao dịch và Tích hợp. Query cũ `?view=personal|sandbox|report` tiếp tục mở được. Sidebar tập trung vào lịch sử chat; nút Ghi lại sự việc đã bỏ. Legacy report URLs giữ tương thích. [Hướng dẫn demo](../DEMO_GUIDE.md)

| File | Trách nhiệm |
| --- | --- |
| index.html | Shell, bốn trang, PhoneFrame, sidebar và analysis dialog native. |
| style.css | CSS entrypoint, import fonts/tokens/base/components và feature styles. |
| tokens.css / fonts.css | Central design tokens, sáu WOFF2 subsets cho 400/600/700. |
| base.css / components.css / components.js | Shell, controls, fields, badges, alert, tabs, native dialogs và safe renderer. |
| boot.js / client.js | First-paint route và common module entry; esbuild bundle cho production. |
| landing.css | Hero, key visual và motion giới thiệu sản phẩm. |
| workspace.css | Chat, history drawer, analysis dialog và tab bằng chứng. |
| simulator.css / developers.css | Phone/scenario picker và hướng dẫn tích hợp, không còn judge.css override. |
| motion.js / motion.css | Scroll reveal một lần, reduced-motion và route visibility. |
| integration.js | Copy code có chủ đích; fallback chọn text khi clipboard không khả dụng. |
| api-client.js | Transport cùng origin, ownership, 202/SSE, JSON/poll fallback, persistence tracking và HTTP errors. |
| assessment.js | Render context, risk, evidence và uncertainty từ state, dùng ở cả hai trải nghiệm. |
| app.js | Routing, i18n, personal sessions, chat, report và lịch sử. |
| simulator-scenarios.js | Lazy GET server-owned synthetic fixtures; không còn source fixture trong browser bundle. |
| simulator.js | Lazy UI state machine, phiên Sandbox và assessment thực của ví demo. |

Hai bề mặt dùng chung `ScamMindAPI.request`, API session workflow và Engine trên máy chủ. UI render dữ liệu bằng textContent, giữ nguyên quyền mà server cấp cho state.intelligence.

## Luồng Kiểm tra an toàn

Empty state có bốn gợi ý nhập liệu và một ô chat. Người dùng kể tình huống, số tiền hoặc dán hội thoại ngay trong ô này. Vùng “Thông tin giao dịch & hội thoại (tùy chọn)” đã được bỏ. Personal tạo transaction rỗng theo mặc định của API; model khai thác thông tin từ nội dung chat. Enter gửi, Shift+Enter xuống dòng và Enter trong lúc IME đang ghép chữ giữ hành vi bộ gõ. Tin nhắn, quick replies và verification guidance lấy từ response thực.

Khi gửi, bubble người dùng, trạng thái xử lý và mục lịch sử tạm xuất hiện ngay trước network request. Session được cấp ID/token qua 202. Client mở fetch SSE có Bearer token tới status URL; event text cập nhật bubble đang soạn sau mỗi câu đã kiểm tra, event done thay bằng result cuối. Structured result hiển thị trước final SQL save và client theo dõi persistence ở nền. JSON/polling 400ms là fallback khi không có SSE. Text đầu phụ thuộc model, SQL guards và sentence buffer. [ADR-0013](../decisions/0013-joint-streaming-long-context.md)

Desktop có history trái và chat chính; assessment nằm dưới dạng details mở khi cần. Tablet cũng dùng assessment collapsible. Mobile có nút mở lịch sử, chat rồi assessment. Trạng thái xử lý phản ánh fetch đang chạy. AI unavailable giữ state đã nhận để người dùng gửi lượt mới có chủ đích. Rate limit, pending request, completion và deletion đều có trạng thái riêng.

Personal API bỏ report intelligence theo quyền hiện tại. Panel vẫn hiển thị decision, response guidance và evidence đã gửi. Chi tiết extraction, missing_information hoặc uncertainty chỉ có khi report hiện diện. OCR ảnh deferred và UI hướng dẫn chép nội dung sang text.

## Lưu trữ và khôi phục

`scammind.history.v2.<id>` trong localStorage giữ ID, owner token, chế độ và metadata giao diện. Phiên đang mở Personal nằm trong sessionStorage. Simulator giữ con trỏ tới phiên tại `scammind.simulator.v1`, và metadata scenarioId/context evolution/outcome được gắn vào mục lịch sử tương ứng. Dữ liệu model và transcript đọc lại bằng GET có token.

Đổi scenario đặt một state UI mới và bỏ con trỏ tới phiên trước. Phiên trước còn trong lịch sử. Khi resume, inputs giao dịch và trigger lấy từ state.input trên server. Context evolution chỉ thêm level thực nhận được. Chỉ thao tác gửi mới tạo inference task. Reload/resume có pending request tự poll GET để nhận kết quả đang xử lý, không gửi lại model request.

User report dùng `/outcome` và lưu ở server; thông báo “Đã tiếp nhận sự việc” không khẳng định final save đã hoàn tất. Outcome thanh toán do server Mock Partner guard xác nhận, tách với status phiên AI. Nếu có session, ghi outcome qua task hiện hữu và theo dõi persistence; không financial DB. [State machine Sandbox](SANDBOX_ARCHITECTURE.md)

## API và lỗi

Session creation mở công khai và trả access_token một lần. Mọi read, message, outcome và delete gắn Bearer token. Simulator dùng /v1/demo/entry, signed receipt và /v1/demo/sessions sau consent, không tự gắn trusted partner context. Personal và Sandbox đi qua cùng middleware cho visitor/IP limits và cùng quota ngân sách AI. Vượt giới hạn hiển thị thông báo, kèm số giây chờ khi có Retry-After.

Nếu timeout hoặc lỗi kết nối làm trạng thái gửi chưa rõ, request_id được giữ lại và UI cho kiểm tra `/requests/{id}`. Complete áp dụng cached result, running tiếp tục poll đến deadline, not_found đọc lại session để đồng bộ revision. Các mã lỗi validation/rate limit trước lượt được giải phóng pending để người dùng sửa hoặc thử lại. Browser không tự gửi lại paid inference.

Personal và Simulator nhận tối đa 64.000 ký tự/field; body 512KiB và toàn prompt 256KiB vẫn
được server kiểm tra. Không tự cắt evidence. UI phân biệt context_limit, quota_exceeded,
provider_timeout và schema/safety validation thay vì gộp mọi trường hợp thành một thông báo.

`persistence=pending` được theo dõi thêm tối đa 30 giây; failed hoặc chưa xác nhận kịp hiện thông báo chưa đồng bộ. Lỗi trước khi có kết quả giữ nội dung ô chat. RAM cache có giới hạn và chỉ hỗ trợ một worker; forced kill có thể mất state chưa commit. SQL ownership, checkpoint và budget reservation vẫn phải thành công trước paid inference. Chi tiết giới hạn tại ADR-0012.

## Thiết kế và xác minh

Thiết kế hiện tại ưu tiên nền sáng, chữ dễ đọc, primary magenta và một hero có sắc mận. Phone và controls giữ phân cấp fintech, motion chỉ dùng entrance/feedback. Giảm chuyển động tôn trọng prefers-reduced-motion. [Design reference](../../design-reference/momo-techday-2026/DESIGN.md)

Browser validation và kết quả nằm tại [báo cáo kiểm tra](../validation/JUDGE_EXPERIENCE_REVIEW.md). Chạy native bằng `./scripts/start_product.ps1`. Frontend có optional esbuild static build tại apps/web/dist. FastAPI chọn build nếu đã tồn tại lúc startup, fallback source khi chưa build. Launcher PowerShell tự build khi dev tools đã cài. API/database/auth không đổi. Xem [Design System](../frontend/DESIGN_SYSTEM.md), [Components](../frontend/COMPONENTS.md) và [Performance](../frontend/PERFORMANCE.md).

## VPS chat profile

Theo [ADR-0014](../decisions/0014-vps-cache-and-chat-experience.md), bubble render paragraph,
bullet và emphasis bằng text nodes. Shared components.js cung cấp renderer; assessment.js giữ adapter và model-suggestion
selection cho Personal/Simulator. Không render model HTML. suggested_questions từ model là
câu user có thể hỏi tiếp, tối đa ba, ưu tiên trước quick_replies cũ. Không gọi model riêng cho chips.
Policy terminal không tự đóng chat; Simulator đọc decision.terminal riêng để hiển thị quyết định.
Busy admission 503/service_busy hoặc queue timeout giữ input, không tự POST lại. Font 400/600/700
đã tự host theo Design System 30/11, chat 16px/1,7. Các ảnh và kiểm tra thật ở [VPS review](../validation/VPS_DEMO_REVIEW.md).

## Saved HTML visual revision

Runtime palette/typography/composition hiện tại theo saved HTML do user cung cấp; Nunito700
cho display, Be Vietnam Pro cho body. conversation-glass.webp là artwork riêng cho hero/empty
state. Header CTA dùng routing hiện có và ẩn ở <=55rem. Không thay API/business flow.
[Provenance/scope](../validation/SAVED_HTML_DESIGN_REVIEW.md); lần này chỉ build/visual review, không retest.

## Responsive và tinh gọn luồng demo

Header fixed, body có offset và scrollbar gutter ổn định giữa route. Hero dùng svh và typography
theo viewport; nội dung dưới fold xuất hiện một lần qua IntersectionObserver. History được đóng
khung; bỏ privacy dialog và task timeline khỏi UI, API không đổi.

Simulator chỉ có một bộ chọn kịch bản dùng chung desktop/mobile, Làm lại, tình huống ngắn,
phone và assessment khi có kết quả. Không còn Cấu hình hoặc Intelligence Monitor. Không đổi
trigger/quyền chia sẻ/state machine/backend. Developers trình bày vị trí trong luồng ngân hàng/ví,
POST session/messages, Bearer ownership, SSE/status recovery, mapping decision và lỗi. Request
examples là tài liệu, không thực thi tự động hoặc giả lập partner production integration.
[Phạm vi và bản render](../validation/UX_REFINEMENT.md).

Landing có ambient CSS và hover feedback theo yêu cầu. motion.js quản lý visibility/reduced-motion
và pointer CSS variables, không tham gia state/transport. Đã gỡ control Tắt/Bật, hiệu ứng tự bật.
Hero có background ribbon gốc; bỏ chapter giới thiệu paper. PhoneFrame cao theo viewport trừ
header và toolbar đã đo, screen cuộn bên trong; observer chỉ cập nhật CSS, không đổi simulator
state machine. [Phạm vi mới](../validation/PRODUCT_SURFACE.md).

Reference refinement chỉ thay Landing: hai heading accent Lora italic, nhịp chapter/CTA composition
và pointer verification signals. Pool8 nodes được tạo khi cần, dùng rAF pointer hiện có và WAAPI,
không liên quan verdict/state/network. [Evidence và nguồn](../validation/REFERENCE_REFINEMENT.md).
