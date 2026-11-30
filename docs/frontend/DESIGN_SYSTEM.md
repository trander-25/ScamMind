# ScamMind Design System

Ngày 30/11/2026. Áp dụng cho Trang chủ, Kiểm tra an toàn, Mô phỏng giao dịch và Tích hợp.
Tham chiếu hiện hành là bản HTML MoMo TechDay do user cung cấp; palette, typography và bố cục
được đối chiếu trực tiếp. Giữ brand ScamMind, thay key visual bằng artwork conversation riêng. Giữ native framework; API/policy refocus theo ADR-0015, không do visual tokens quyết định.

## Nguồn chuẩn và thứ tự

`apps/web/tokens.css` là nguồn runtime duy nhất cho palette, semantic colors, type scale,
spacing, radius, shadows, duration, container và phone geometry. `style.css` import fonts,
tokens, base, components và bốn bề mặt. Production build gộp/minify thành một stylesheet;
không duy trì thêm một bảng màu JSON độc lập có nguy cơ lệch runtime.

| Lớp | File | Trách nhiệm |
| --- | --- | --- |
| Foundations | tokens.css, fonts.css | Giá trị dùng chung, font tự host |
| Shell | base.css, boot.js | Reset, header/footer, navigation, first-paint route |
| Primitives | components.css, components.js | Controls, fields, badge, feedback, tabs, dialog, safe text |
| Features | landing.css, workspace.css, simulator.css, developers.css | Composition theo mục đích trang |
| Feature state | app.js, simulator.js | Session/view/interaction; không đặt trong primitive |
| Transport | api-client.js | Ownership, request, SSE/poll, persistence; không đổi ở đợt UI này |

## Màu sắc và ngữ nghĩa

| Vai trò | Token | Giá trị |
| --- | --- | --- |
| Primary action | --brand | #d42a87 |
| Primary hover / brand text | --brand-dark | #a50064 |
| Selected / user bubble | --pink-light | #fef1f9 |
| Nội dung chính | --ink | #2a0a1d |
| Nội dung phụ | --muted | #6b5d66 |
| Nền trang / mặt phẳng | --paper / --surface | #ffffff / #ffffff |
| Nền thao tác phụ | --surface-muted | #fff8fc |
| Border | --line | #eddae7 |
| Success | --success / --success-surface | #126044 / #eaf7ef |
| Warning | --warning / --warning-surface | #82321e / #fff3e9 |
| Error | --danger / --danger-surface | #941d3e / #fff0f3 |

Risk luôn có nhãn văn bản. Màu không thay thế ý nghĩa hoặc nguồn dữ liệu. Không tự đổi risk
để hợp palette. Warning/analysis chỉ render từ state/policy hiện có. Light theme là lựa chọn
hiện tại cho đọc hội thoại; chưa thêm dark theme hoặc nút theme không có yêu cầu sử dụng rõ.

## Typography

Body dùng Be Vietnam Pro tự host WOFF2, hai unicode subsets Latin/Vietnamese, ba weights **400/600/700**.
Display dùng Nunito700, thêm hai WOFF2 Latin/Vietnamese theo OFL, thay cho font độc quyền của nguồn.
Accent dùng Lora600 italic ở hai heading Landing, không dùng cho hero, body hoặc controls.
Hai subsets Latin/Vietnamese tự host, tổng29.128 bytes; license tại media/OFL-Lora.txt.
Lora tạo giọng chữ riêng thay vì mô phỏng chữ ký MoMo; không dùng synthetic italic.
Đã bỏ 500/800 và bốn font files tương ứng; 600 dùng cho controls/emphasis, 700 cho wordmark/display.
Không dùng synthetic bold. Preload regular Latin/Vietnamese, các weight còn lại tải theo nhu cầu.

- Body: 16px, line-height 1,65; chat 16px/1,7, input 16px để tránh mobile zoom.
- `--text-xs`: 12px cho metadata; `--text-sm`: 14px cho controls/secondary copy.
- H1 hero fluid theo cả chiều rộng/cao viewport; có rule riêng cho tablet dọc và landscape thấp.
  Section heading 1,65–2,5rem; tracking −0,035em.
- Nội dung đọc thường giới hạn 65–75ch. Giá trị tiền/ngày giờ dùng tabular numerals.
- Vietnamese/English đi qua i18n hiện tại; không nhúng business copy vào primitive.

## Spacing, hình dạng và phân cấp

Spacing dùng scale 4/8/12/16/20/24/32/40/48/64px và section spacing fluid.
Radius: 10px cho controls/fields, 20px cho panels/cards. Phone bezel là ngoại lệ
hình học có token riêng. Feature-specific measures như chiều cao phone/column không phải
primitive mới; giữ chúng trong feature stylesheet nếu chỉ có một trách nhiệm.

Surface thông thường dùng border. Overlay dùng shadow; không ghép nhiều halo và blur.
Landing có hero tương phản và các section thoáng. Chat ưu tiên chiều cao hội thoại/composer.
Không áp chiều cao một viewport cho các thao tác hoặc tài liệu đọc.

## Responsive và tương tác

Breakpoints cùng convention cũ: 68rem xếp assessment xuống dưới; 55rem thu phone spacing;
42rem chuyển mobile; 23rem navigation hai hàng để giữ nhãn rõ. Media queries dùng literal
vì CSS custom properties không hoạt động trong điều kiện media query.

Controls chính tối thiểu 44px. Links/chips/cards có hover; linked card nâng 2px, press button
dịch 1px. Focus ring luôn hiện khi dùng bàn phím, keyboard tabs giữ roving tabindex.
Native dialog giữ focus/Escape/focus restoration của browser. Các header được tách khỏi
business state; không tạo nút trang trí không có action.

Header dùng fixed và body offset theo --header-height; scrollbar-gutter:stable giữ cùng mép
navigation giữa route dài/ngắn. Hero tối thiểu calc(100svh - header); tablet dọc stack artwork,
mobile giữ hai dòng heading và landscape thấp thu gọn copy/actions. Không ép fixed height:
khi zoom hoặc nội dung dài hơn, trang vẫn tăng chiều cao để không che nội dung.
History có surface/border/radius riêng. Simulator dùng scenario cards desktop, native select mobile và khung tình huống,
không settings/monitor/guide banner. Phone cao theo phần còn lại của viewport sau header/toolbar,
giới hạn46rem, content scroll bên trong. ResizeObserver đo toolbar thực khi đổi ngôn ngữ/font.
Mobile ưu tiên phone trước tình huống/assessment; desktop phone sticky khi cuộn phần bên cạnh.
Tích hợp là hướng dẫn thay Mock Partner bằng real backend, không trang giới thiệu.

## Motion và biểu tượng

Duration 140/220/480ms; scroll reveal dùng token opacity750ms/transform900ms, easing riêng
cubic-bezier(.22,.75,.25,1), delay nhóm 70/140ms. Reveal được kéo dài nhẹ theo yêu cầu user,
không kéo dài hover/button feedback.
Hover dùng transform/background/border, hero vào một lần. Các nhóm dưới fold xuất hiện một lần
qua IntersectionObserver với rise/left/right/scale, chỉ animate opacity/transform.
Theo yêu cầu tăng tương tác trang chủ, hero/context/defense có ambient gradient chuyển động
18s, artwork float7s và pointer displacement tối đa12×8px trên fine pointer. Không di chuyển
chữ hoặc khung bấm theo chuột. Background gradient được dựng tĩnh trên pseudo-element, chỉ
animate transform/opacity. Hiệu ứng tự bật, không có nút Tắt/Bật hoặc icon video/play/pause.
Dừng khi offscreen, hidden hoặc route khác; vẫn tôn trọng reduced-motion của hệ điều hành.
Không có scroll-jacking,
WebGL hoặc video background. Hero có thêm dấu xác minh/nút nối theo chuột: pool tối đa8 nodes,
tối thiểu110ms/32px giữa hai lần phát, fade900ms, chỉ ở fine pointer và ngoài copy/CTA. Đây là
trang trí aria-hidden, không biểu thị kết quả phân tích. Dừng/xóa khi rời hero, hidden, đổi route
hoặc reduced-motion. Chat/Simulator/Developers không thêm ambient motion.
Card giữ nguyên hitbox, hover tint/full border, heading/CTA dịch nhẹ, underline dưới chính CTA.
Defense card có một glint khi hover; experience card đổi ánh sáng và icon, button có sweep/arrow.
Loading dots/ring chỉ xuất hiện khi đang làm việc. `prefers-reduced-motion` tắt toàn bộ animation
và transition; nội dung vẫn hiển thị đầy đủ. Selection/caret/scrollbar cũng dùng palette chung.

Lucide Static **1.84.0**, 11 glyphs được chọn, inline SVG symbols giữ IDs cũ. Không tải toàn bộ
icon library hoặc dùng icon font. Giấy phép ISC/MIT upstream ở media/LICENSE-Lucide.txt.
Favicon và hero illustration ScamMind được giữ; không dùng tài nguyên độc quyền MoMo.

Hero có background gốc `media/hero-ribbon.webp` tạo mới bằng imagegen: dải kính/satin hồng,
vùng trái tối cho HTML heading/CTA, cover theo viewport; artwork conversation vẫn là layer riêng.
Không nhúng chữ hoặc nút vào ảnh. Đã bỏ chapter giới thiệu paper khỏi trang chủ.
[Nguồn asset và phạm vi](../validation/PRODUCT_SURFACE.md).

Đối chiếu thêm hai screenshot TechDay/Careers do user cung cấp: duy trì nhịp nền trắng/hồng/mận,
highlight riêng hàng ScamMind trong problem flow, nối các bước defense và CTA composition lệch
1.15/.85. Card mô phỏng dùng lại ribbon gốc; card trợ lý nền trắng. Heading cuối đổi thành
“Bắt đầu từ điều bạn cần.”; không thêm nội dung tuyển dụng/sự kiện hoặc claims mới.
[Phạm vi và nguồn tham khảo](../validation/REFERENCE_REFINEMENT.md).

[Component API](COMPONENTS.md) · [Performance](PERFORMANCE.md) ·
[Actual verification](../validation/UI_SYSTEM_REVIEW.md).

Saved-HTML revision: navigation underline, desktop CTA, context cards trên ambient pink, dark defense
loop, experience cards có nền tương phản. Chat có artwork conversation, toolbar hồng nhạt và user
bubble hồng. Các fixture và adapter/business logic giữ nguyên; presentation đã chuyển sang select.
Không retest theo yêu cầu user; build và xem screenshot viewport/scroll/reduced-motion.
[Source provenance và actual scope](../validation/SAVED_HTML_DESIGN_REVIEW.md).
[Responsive/UX revision](../validation/UX_REFINEMENT.md).
[Motion trang chủ](../validation/LANDING_MOTION.md).
