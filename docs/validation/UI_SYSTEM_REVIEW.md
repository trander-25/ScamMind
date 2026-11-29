# UI system review — 30/11/2026

Frontend thuần được refactor trên develop. Giữ API, authorization, session/ownership, SSE,
database và LLM logic. Thay đổi server chỉ chọn static build khi có và cho asset revalidation.
Không có inference thật trong đợt UI; không benchmark/load test hoặc Docker.

## Thiết kế và component

- Central tokens, CSS theo trách nhiệm, native UI primitives có JSDoc.
- Lucide Static subset 11 glyphs, license upstream; font Be Vietnam Pro còn 400/600/700.
- Common esbuild bundle + lazy Simulator, early route selection, nội dung default Việt khi build.
- Không thêm React, Tailwind, shadcn runtime hoặc nhiều animation libraries. Đã đọc official
  shadcn/Lucide docs: chọn native components và SVG subset phù hợp nền tảng hiện có.
- Xóa judge.css override, pointer-motion script, bốn font 500/800 files không còn dùng.
- Không có runtime JS package dependency cần gỡ; toolchain mới là devDependencies pin/lock.

## Lượt visual polish cuối theo yêu cầu mới

User nhận xét controls vẫn có cảm giác template và yêu cầu **không chạy lại test**. Đã đổi
controls thành 8px radius, dùng shadow nhẹ có offset cho primary, secondary giữ màu chữ ink;
primary Simulator có arrow. Navigation dùng underline thay selected pill. Chat empty state
canh trái, bốn gợi ý thành các hàng icon/text, follow-up thành text rows. Assistant content
bỏ nền bubble; sidebar/assessment bớt panel frame. Context cards và scenario selector chuyển
thành các nội dung phân cách bằng rule, selected scenario có dấu chọn gắn aria-pressed.

Đã build và chụp/xem bản hiển thị desktop/mobile. Không chạy lại Lighthouse, axe, lint, typecheck
hoặc functional tests sau lượt polish cuối. Các số ở dưới thuộc bản ngay trước lượt đó, không
được coi là xác nhận chất lượng hoặc hiệu năng của từng pixel bản cuối.
Ảnh cuối: local/design-system-review/polish-*.png.

## Số đo lab trước lượt polish cuối

Native Uvicorn/Chrome trên Windows, source trước thay đổi so với static production build sau
refactor. Lighthouse 13.6.0, mobile/desktop default throttling, một cold navigation mỗi route/device.
Không có CI median, field cohort, actual low-end phone hoặc public-host SLO.

| Route | Preset | Performance trước → sau refactor | LCP giây | CLS |
| --- | --- | --- | --- | --- |
| / | mobile | 87 → 99 | 3.087 → 1.608 | 0.1567 → 0.0003 |
| / | desktop | 100 → 100 | 0.773 → 0.614 | 0.0334 → 0.0003 |
| /protect | mobile | 90 → 100 | 3.604 → 1.211 | 0.0057 → 0.0009 |
| /protect | desktop | 99 → 100 | 0.864 → 0.387 | 0.0001 → 0.0005 |
| /sandbox | mobile | 87 → 99 | 3.336 → 1.593 | 0.0002 → 0.0452 |
| /sandbox | desktop | 100 → 100 | 0.744 → 0.410 | 0.0001 → 0.0015 |
| /developers | mobile | 94 → 99 | 3.077 → 1.598 | 0.0002 → 0.0003 |
| /developers | desktop | 100 → 100 | 0.718 → 0.400 | 0.0139 → 0.0002 |

Accessibility / Best Practices / SEO đều 100 ở các lab runs. Điểm tổng không bao phủ mọi rule:
label-content-name-mismatch của nút language vẫn tồn tại ở lượt đầu dù score 100. Đã sửa để
accessible name bắt đầu bằng EN/VI; vòng sau rule đó pass. Axe sau refactor gồm WCAG 2 A/AA,
2.1 A/AA và 2.2 AA: không có violation ở bốn route × desktop/mobile. Baseline axe ban đầu
chưa bật tag 2.1 A, không so trực tiếp counts của hai cấu hình đó.

INP **chưa đo**. TBT 0–50ms ở lab run sau chỉ là proxy, không phải field INP. CLS Sandbox
khoảng 0,045 do lazy feature completion vẫn dưới budget 0,1. Lighthouse còn diagnostics về
CSS dùng chung chưa dùng ở route, local document latency, dependency chain và bfcache.
Không xóa chức năng hoặc bỏ cảnh báo để đạt điểm. Mechanical detector Impeccable không resolve
được /assets/style.css theo FastAPI mount nên báo flat type hierarchy sai (16px tất cả heading);
computed browser styles và screenshots cho thấy type scale đang có. Không sửa kit để xóa warning.

## Bytes và toolchain

Trước: common JavaScript 28.115 bytes gzip, CSS 10.317 bytes gzip, mọi route tải Simulator.
Sau refactor trước polish: common JavaScript 13.507 bytes gzip, Sandbox tổng 24.115; CSS 7.762.
Sau visual polish cuối: build common JS/client+boot 13591 bytes gzip;
CSS 8070 bytes gzip. Đây là zlib-computed bytes,
không là encoded wire bytes của native Uvicorn. Caddy template có UI-only zstd/gzip; chưa validate
ở host. Build artifact được ignore, source và lockfile được giữ.

Dev tools: esbuild 0.28.2, ESLint 10.16.0, TypeScript 7.0.2, Lighthouse 13.6.0,
axe-core/playwright 4.14.1, playwright-core 1.65.1. Không đưa node_modules lên Git hoặc VPS runtime.

## Verification đã chạy trước visual polish cuối

- Static esbuild production build hoàn tất; build lại sau polish để phục vụ code mới.
- ESLint pass trên frontend/build/audit scripts; JSDoc TypeScript check components.js pass.
- 47 targeted Python tests pass, một existing Starlette TestClient deprecation warning.
- Ruff/format và mypy phạm vi static server change pass sau sửa formatting test mới.
- Existing Playwright suite: 7 synthetic UI scenarios, 1440/820/390/320, pass; không gọi AI.
- Lazy module smoke: download failure → Alert/Retry → wallet, deduplicate module, reduced motion,
  hover, native dialog Escape/focus restoration, four widths pass. Một locator home trùng brand/nav
  ban đầu đã sửa bằng nav selector rồi chạy lại, không đổi expected behavior.
- Native browser lifecycle: final PostgreSQL write, reload, cross-tab history và delete pass,
  không inference. Đây là luồng report legacy còn giữ compatibility.

Không chạy full research suite, LLM evaluation, dataset processing hoặc costly API tests.
Chưa validate trên VPS thật, mobile hardware, Linux/Caddy/HTTPS, public network hoặc assistive
technology thật. Final visual polish chỉ được xem screenshot theo yêu cầu không retest.

[Design system](../frontend/DESIGN_SYSTEM.md) · [Component API](../frontend/COMPONENTS.md) ·
[Performance policy](../frontend/PERFORMANCE.md) · [Machine-readable metrics](frontend-metrics.json).

Nguồn chính thức:
[shadcn installation](https://ui.shadcn.com/docs/installation/manual),
[Lucide static](https://lucide.dev/guide/static), [Lucide license](https://lucide.dev/license),
[esbuild](https://esbuild.github.io/api/), [Web Vitals](https://web.dev/articles/vitals),
[Caddy encode](https://caddyserver.com/docs/caddyfile/directives/encode).
