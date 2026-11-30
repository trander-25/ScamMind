Landing visual refinement: problem-flow căn icon/heading/body theo grid rõ ràng; contribution
chapter trắng/hồng nhẹ với hai responsibility panels cùng tông, list và dấu cộng. Mobile xếp dọc, dùng
reveal/reduced-motion và lifecycle ambient hiện hữu. Nền drift/glint/icon hover không tham gia
state; spacing section/Experience được nới, không đặt hai mảng sáng/tối sát nhau. Không đổi API/core/session/LLM.
[Actual visual review](../validation/LANDING_CHAPTER_REFINEMENT.md).

# Current product surface — 2026-11-30

Giữ native shell/tokens/artwork/motion, theo master refocus và ADR-0015. Home lần lượt: hero
bảo vệ quyết định, problem APP ngoài app, partner/Core contribution, context cards, cognitive
loop5 bước, hai experiences và CTA. Không research/production metrics. Các context levels không
là mục tiêu bắt buộc. Personal gửi trực tiếp, không checkbox/notice consent trong demo;
assessment hiện trực tiếp bên phải trên desktop, chat message luôn mang hướng dẫn chính. Enter gửi/IME giữ nguyên.

Simulator9 scenarios: một radio grid hai cột dùng chung desktop/mobile; phone amount với người nhận có sẵn/review,
zero-LLM quick screen, partner warning, adaptive interview/evidence, explanation,
decision, server-confirmed mock outcome. No hidden story to model. Draft stream không quyết
định payment. Integration page ưu tiên B2B2C/trách nhiệm đối tác và thay Mock Partner bằng real
partner. Technical reference thu gọn chứa key/entry/session/message contracts. API không đổi.

Demo refinement mới: client gửi consent=true khi người dùng bắt đầu kiểm tra, không có screen
xin consent riêng; partner_consent=false, conversation/evidence sharing vẫn có lựa chọn.
Flag kỹ thuật không chứng minh informed consent; real partner vẫn theo API consent contract.
Build/ESLint/static browser review ở 11 kích thước, không SQL/inference/API runtime. Xem
[Responsive review](../validation/MOBILE_DEMO_REFINEMENT.md). Source mới chưa push/deploy;
live main vẫn 7eaa876. Các số đo runtime trước đó chỉ có giá trị cho deployment tương ứng.

Chat/Simulator dùng --app-height/--app-top từ visualViewport (resize/scroll qua một rAF;
pinch zoom không kích hoạt reflow), fallback innerHeight/100dvh. Body chỉ khóa scroll ở route
thao tác; messages/phone screen/sidebar tự scroll. Header <=55rem dùng hai hàng; visible height
<460px dùng một hàng. Mobile phone bỏ bezel, chiếm toàn chiều rộng; Situation dialog giữ cùng
sidebar node. Home/Integration cuộn trang bình thường và có footer mới ba cột, mobile hai cột.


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

Desktop có history bên trái, chat giữa và assessment trực tiếp bên phải. <=68rem mở assessment
qua dialog để chat đủ rộng. Mobile mở history
bằng drawer và assessment qua nút Phân tích/dialog, không thêm hàng kéo dài trang. Composer luôn
ở đáy vùng nhìn thấy. Trạng thái xử lý phản ánh fetch đang chạy. AI unavailable giữ state đã nhận
để người dùng gửi lượt mới có chủ đích. Rate limit, pending request, completion và deletion giữ nguyên.

Personal API bỏ report intelligence theo quyền hiện tại. Panel vẫn hiển thị decision, response guidance và evidence đã gửi. Chi tiết extraction, missing_information hoặc uncertainty chỉ có khi report hiện diện. OCR ảnh deferred và UI hướng dẫn chép nội dung sang text.

## Lưu trữ và khôi phục

`scammind.history.v2.<id>` trong localStorage giữ ID, owner token, chế độ và metadata giao diện. Phiên đang mở Personal nằm trong sessionStorage. Simulator giữ con trỏ tới phiên tại `scammind.simulator.v1`, và metadata scenarioId/context evolution/outcome được gắn vào mục lịch sử tương ứng. Dữ liệu model và transcript đọc lại bằng GET có token.

Đổi scenario đặt một state UI mới và bỏ con trỏ tới phiên trước. Phiên trước còn trong lịch sử. Khi resume, inputs giao dịch và trigger lấy từ state.input trên server. Context evolution chỉ thêm level thực nhận được. Chỉ thao tác gửi mới tạo inference task. Reload/resume có pending request tự poll GET để nhận kết quả đang xử lý, không gửi lại model request.

User report dùng `/outcome` và lưu ở server; thông báo “Đã tiếp nhận sự việc” không khẳng định final save đã hoàn tất. Outcome thanh toán do server Mock Partner guard xác nhận, tách với status phiên AI. Nếu có session, ghi outcome qua task hiện hữu và theo dõi persistence; không financial DB. [State machine Sandbox](SANDBOX_ARCHITECTURE.md)

## API và lỗi

Session creation mở công khai và trả access_token một lần. Mọi read, message, outcome và delete gắn Bearer token. Simulator dùng /v1/demo/entry, signed receipt và /v1/demo/sessions khi entry cần AI, gửi consent=true theo demo UX, không tự gắn trusted partner context. Personal và Sandbox đi qua cùng middleware cho visitor/IP limits và cùng quota ngân sách AI. Vượt giới hạn hiển thị thông báo, kèm số giây chờ khi có Retry-After.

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
state. Header CTA dùng routing hiện có và hiện nay ẩn ở <=68rem để navigation không tràn. Không thay API.
[Provenance/scope](../validation/SAVED_HTML_DESIGN_REVIEW.md); lần này chỉ build/visual review, không retest.

## Responsive và tinh gọn luồng demo

Header fixed; trang đọc có scrollbar gutter ổn định, route chat/phone khóa outer scroll và dùng
visual viewport. Hero dùng svh/fluid typography; nội dung dưới fold xuất hiện một lần qua
IntersectionObserver. History được đóng khung; bỏ privacy dialog/task timeline, API không đổi.

Simulator có sáu tình huống chính trong lưới hai cột, mỗi lựa chọn có tên và mô tả ngắn. Nút
**Xem thêm tình huống** mở các fixture còn lại. Mobile dùng cùng danh sách trong dialog.
Luồng vào thẳng bước nhập tiền, có thể đổi người nhận mẫu và xem nhãn trong bottom sheet.
Owner-scoped session API dùng chung. Demo API tách payment-status, payment-review và payment-outcome
để điều hướng theo quyền thanh toán hiện tại. Wallet actions ghim đáy khung. UI gửi technical consent
flag khi mở hỗ trợ. [Luồng giao dịch chi tiết](SANDBOX_ARCHITECTURE.md)
Developers ưu tiên B2B2C/ownership/ba bước kết nối, POST session/messages, Bearer/SSE/recovery,
mapping decision/lỗi nằm trong details. Request examples là tài liệu, không tự thực thi.
[Phạm vi và bản render mới](../validation/MOBILE_DEMO_REFINEMENT.md).

Landing có ambient CSS và hover feedback theo yêu cầu. motion.js quản lý visibility/reduced-motion
và pointer CSS variables, không tham gia state/transport. Đã gỡ control Tắt/Bật, hiệu ứng tự bật.
Hero có background ribbon gốc; bỏ chapter giới thiệu paper. PhoneFrame cao theo viewport trừ
header và toolbar đã đo, screen cuộn bên trong; observer chỉ cập nhật CSS, không đổi simulator
state machine. [Phạm vi mới](../validation/PRODUCT_SURFACE.md).

Reference refinement chỉ thay Landing: hai heading accent Lora italic, nhịp chapter/CTA composition
và pointer verification signals. Pool8 nodes được tạo khi cần, dùng rAF pointer hiện có và WAAPI,
không liên quan verdict/state/network. [Evidence và nguồn](../validation/REFERENCE_REFINEMENT.md).
