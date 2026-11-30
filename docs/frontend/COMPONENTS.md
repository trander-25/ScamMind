Landing responsibility comparison: .boundary-grid có hai article semantic và dấu cộng
aria-hidden. Icon sprite hiện hữu; heading/ul thể hiện hai trách nhiệm song song, không là
controls hoặc payment actions. .problem-flow cố định grid cell cho SVG/h3/p và cùng inset.

Demo wallet: #sim-scenario-options là radio grid hai cột cho sáu tình huống chính với mô tả
VI/EN. #sim-scenario-more hiển thị phần còn lại khi người dùng chọn xem thêm. #sim-wallet-summary
hiện ba tín hiệu của ví bên dưới tình huống đang chọn.

# Component catalog

Refocus2026-11-30 giữ primitives; recipient-card, payment-receipt,
purpose choices và phone actions do Simulator sở hữu, không payment policy local.
Demo đã bỏ consent checkbox/screen; technical consent flag vẫn theo API, report false.
Personal assessment sidebar/dialog do app/workspace sở hữu. Entry/scenario API đọc server,
không fixtures AI trong components. Core/partner contracts theo ADR-0015.

API tại `apps/web/components.js`, tên runtime `window.ScamMindUI`. Source có JSDoc và được
check bằng TypeScript; các feature legacy vẫn là JavaScript. Không thêm React runtime.
Các primitive không biết session, model, payment, database hoặc i18n; caller truyền text/callback.

## JavaScript API

| API | Input / output | Sử dụng thực tế |
| --- | --- | --- |
| element(tag, text, className) | Native typed HTMLElement; textContent an toàn | app.js và assessment.js; simulator dùng qua assessment adapter |
| icon(name, label?) | SVG use trong symbol sprite; label hoặc aria-hidden | Glyph dùng chung, giữ IDs hiện có |
| button(options) | HTMLButtonElement; label, onClick, variant, className, disabled, type | Tất cả nút động trong Simulator và retry module |
| field(options) | Label chứa input/textarea; label, id, value, type, maxLength | Form giao dịch, trả lời và evidence trong Simulator |
| badge(label, tone, className) | Span có semantic tone | Context badge trong shared assessment |
| alert(target, message, tone) | Cập nhật live region đang có, giữ DOM identity | Error/success của Personal |
| selectTab(active, tabs, focus) | aria-selected, tabindex, panel.hidden | Hai tab Đánh giá/Bằng chứng trong analysis dialog |
| renderMessage(target, value) | Paragraph, list, bold bằng text nodes | Cùng renderer cho Personal/final/stream và Simulator |
| loadScript(src) | Promise<void>, deduplicate theo src; thất bại cho phép retry | Hai feature scripts Simulator |

Button variants: primary, secondary, ghost, danger. `type` mặc định button để không vô tình
submit form. Feature `recipient` dùng composition class của Simulator, không
đưa transaction semantics vào primitive. Field `value` nhận string/number; textarea giữ cap
64.000 ký tự theo interface hiện tại. Checkbox/select dùng native controls và style `.field`.

```javascript
const UI = window.ScamMindUI;
const retry = UI.button({
  label: translatedRetry,
  variant: 'secondary',
  onClick: retryFeature,
  disabled: loading,
});
const amount = UI.field({label: translatedAmount, id: 'amount', type: 'number', value: 0});
```

Không truyền model HTML vào DOM. `renderMessage` chỉ nhận cú pháp nhỏ: dòng paragraph,
`-`/`*`/`•`/numbered bullets và `**bold**`. HTML, link, script hoặc arbitrary Markdown không
được thực thi. Renderer tạo DocumentFragment rồi thay một lần, tránh nhiều live DOM writes.

## Component bằng semantic HTML/CSS

| Component | Contract | Trách nhiệm |
| --- | --- | --- |
| Button / IconButton | .button + .solid/.outline hoặc .icon-button | Focus, hover, disabled, hit target |
| Card | .ui-card hoặc feature-specific context-card | Shared surface/radius; caller giữ nội dung |
| Badge / RiskState | .ui-badge, .risk-card[data-risk] | Màu + nhãn văn bản; không suy ra mức risk |
| Alert | .alert.error/.success, role alert/status có sẵn | Lỗi có hướng xử lý, không toast che mất transcript |
| Dialog / Sheet | dialog.sheet, aria-labelledby, .sheet-heading/content | Native focus/Escape, backdrop tĩnh; không blur |
| Tabs | role tablist/tab/tabpanel + .analysis-tabs | Keyboard Arrow/Home/End tại feature adapter |
| DataTable | .table-scroll + native table | Header/body, horizontal scroll, focusable region |
| Loading | .dots / .loading-ring + role status | Chỉ dùng lúc request/module thực đang chạy |
| EmptyState | .chat-empty, .empty-icon | Personal truyền copy/gợi ý; không chứa inference giả |
| Header / Footer | .site-header/nav/footer, .wrap | Header bốn route; footer brand/Experience/Partners ở Home/Integration |
| Sidebar / Drawer | .history-panel + history-open | Lịch sử và mobile overlay; state thuộc app.js |
| ScenarioPicker | native radios #sim-scenario-options | Một lưới hai cột cho mọi viewport; đổi fixture, không gọi AI |
| WalletSignal / WalletActions | .wallet-signal / #sim-actions | Nhãn receiver_risk mở sheet chi tiết. Nút chính cố định dưới vùng cuộn. |
| WalletResult | .wallet-result | Biên nhận có số tiền, người nhận và trạng thái từ API demo |
| ScenarioDialog | #sim-scenario-dialog + #sim-info | Mobile chuyển cùng #sim-sidebar vào native dialog; đóng khi đổi route/breakpoint |
| IntegrationOverview | .integration-intro, .partner-chain, .partner-steps | Mô hình B2B2C, ownership, hành trình tích hợp; reference trong details |
| IntegrationCode | .code-panel + data-copy-code | Mẫu request từ contract hiện có; sao chép bằng integration.js |
| StoryReveal | data-reveal + motion.js/motion.css | Một lần khi vào viewport, transform/opacity, reduced-motion và print |

Ví dụ bảng giữ semantic th/td, tên region và tabindex cho keyboard scrolling. Input luôn có
label kể cả khi composer dùng visually-hidden label. Icon-only button phải có accessible name.
Không tạo DatePicker, Chart, Pagination, Toast service hoặc Switch khi chưa có use case.

## Feature composition và tái sử dụng

`client.js` import i18n, components, transport, assessment và Personal app. Simulator/fixtures
tải đúng một lần khi mở Sandbox, rồi tái dùng khi đổi route. Lỗi tải có Alert + Retry thực;
không gọi model hoặc tạo session để thử lại module. History/resume, SSE, request recovery,
translation và decision handling giữ contract hiện tại.

Khi thêm UI: chọn primitive/semantic recipe trước; nếu có composition cùng ý nghĩa lặp lại
nhiều lần mới trích xuất. Không biến một layout chỉ dùng một lần thành lớp abstraction rộng.
Sửa component phải kiểm caller Personal lẫn Simulator, build lại, kiểm bàn phím và các trạng thái.

Visual polish: button label nằm trong span.button-label; primary có SVG arrow trang trí.
Simulator có radio grid hai cột. Mobile đặt nút Tình huống ngay trong header ví và nút Làm
lại trong dialog. PhoneFrame là flex column với action dock riêng, các nút ngắn xếp ngang trên
mobile. Màn chuyển tiền bắt đầu ở số tiền với người nhận đi kèm tình huống. Viewport thấp và đủ
rộng xếp người nhận, form và biên nhận thành cột. app.js queueViewportSync cập nhật --app-height/--app-top
và compact/short viewport attributes bằng một rAF; không reflow khi pinch zoom. Composer giữ đáy
vùng nhìn thấy; Personal desktop history trái, chat giữa, assessment trực tiếp bên phải. <=68rem
assessment qua dialog, history drawer nằm trong workspace. Shared assessment render theo section
heading/list, không details/summary; source types dịch thành tên dễ đọc.
Không còn consent interstitial, privacy dialog,
Intelligence Monitor hoặc tab Nhật ký trong UI. Session ownership/delete/restore giữ nguyên.

motion.js dùng IntersectionObserver, bỏ observation sau lần xuất hiện, không có vòng lặp scroll.
Các kiểu rise/left/right/scale có delay nhóm 0/70/140ms. Transition entrance được gỡ khi xong
để hover của card trở về timing riêng. Nội dung hiện mặc định khi thiếu JS/observer hoặc giảm motion.

Landing interaction mở rộng trong cùng motion.js/landing.css: `data-ambient` đánh dấu ba
background; observer riêng cấp `data-ambient-active` khi visible và route home. CSS pause qua
custom property, không reset chu kỳ lúc ra/vào viewport. Pointermove chỉ queue một rAF cập nhật
hai CSS variables ở hero; không có rAF loop hoặc network request. Hiệu ứng luôn tự bật, đã gỡ
#ambient-toggle và manual pause state; reduced-motion dừng spatial motion. Không có icon
video/play/pause. Card hover dùng pseudo-element/inner content, giữ target đứng yên.

HeroPointerSignal trong motion.js/landing.css dùng Web Animations API trên pool8 span tái sử
dụng, không thư viện/canvas. Geometry là checkbox và hai node nối, không sao/mascot từ nguồn.
Layer pointer-events:none và aria-hidden, không bắt click hoặc thêm tab stop. Không phát trên
copy/CTA; mobile/reduced-motion giữ nội dung tĩnh. CSS duration được đọc đúng cả ms/s vì minifier
có thể đổi900ms thành .9s. Không có animation loop JS hoặc request model cho hiệu ứng này.
