# Component catalog

Refocus2026-11-30 giữ primitives; native consent checkbox, recipient-card, payment-receipt,
purpose choices, scenario cards và phone actions do Simulator sở hữu, không payment policy local.
Personal consent và assessment details do app/workspace sở hữu. Entry/scenario API đọc server,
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
| Header / Footer | .site-header/nav/footer, .wrap | Một shell cho bốn route, current-page indicator |
| Sidebar / Drawer | .history-panel + history-open | Lịch sử và mobile overlay; state thuộc app.js |
| ScenarioPicker | native select #sim-mobile-scenario | Một bộ chọn cho mọi viewport; đổi fixture, không gọi AI |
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
Simulator dùng một select thay cho danh sách scenario cards và dialog Cấu hình. Tình huống đặt
sau phone trên mobile để phone chiếm vùng trải nghiệm đầu tiên; assessment chỉ mở khi có kết quả.
PhoneFrame là flex column, screen scroll, chrome không shrink; toolbar ResizeObserver cung cấp
--simulator-controls-height cho CSS tính chiều cao còn lại của viewport. Không còn privacy dialog,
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
