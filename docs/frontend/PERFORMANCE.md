Motion bổ sung ở problem/contribution dùng CSS transform/opacity, data-ambient và observer
hiện có để pause khi section ngoài màn hình/tab hidden/route khác; reduced-motion tắt animation.
Không thêm pointer handler, animation library, timer hoặc assets. Không đo lại FPS/INP/CPU;
[visual review](../validation/MOTION_AND_SPACING_REFINEMENT.md) không là performance benchmark.

# Frontend performance policy

Refocus2026-11-30: normal/quick screen zero LLM/no AI session, lazy scenario loader chỉ GET
server JSON. Entry request vẫn có network roundtrip; không claim instantaneous/SLO từ source.
Model/key/budget/deadlines/queue/cache giữ nguyên. Scoped build/screenshots, không chạy lại
Lighthouse/load/API hoặc dùng scores cũ cho refactor. Xem COGNITIVE_DEFENSE_REVIEW.md.

Không dùng hiệu ứng để đổi lấy độ trễ. Backend/LLM latency được đo riêng với page rendering;
điểm Lighthouse không đại diện thời gian trả lời AI hoặc production concurrency.

Demo responsive refinement: visualViewport resize/scroll và window resize dùng chung một
requestAnimationFrame để cập nhật chiều cao/offset; không timer loop, không thêm dependency
hoặc network/inference. Sidebar mobile di chuyển cùng DOM node vào dialog, không dựng bản sao.
Min-height:0/grid minmax(0,1fr) cho phép phone/messages cuộn bên trong, không ép trang dài.
Đợt này chỉ build, scoped ESLint và static browser fixtures, không đo lại Lighthouse/field SLO.
Kích thước build và giới hạn kiểm tra ở [review](../validation/MOBILE_DEMO_REFINEMENT.md).

## Budget và cách diễn giải

| Chỉ tiêu | Mục tiêu |
| --- | --- |
| Lighthouse Performance | >=90 mobile/desktop |
| Accessibility / Best Practices | >=95 |
| SEO trên public page | >=90 |
| LCP / CLS | <=2,5s / <=0,1 |
| INP | <=200ms trong dữ liệu tương tác thực, chưa có field cohort |
| Initial JavaScript | <200KB gzip, ưu tiên thấp hơn nhiều |

Lighthouse navigation không đo field INP. TBT và scripted interactions chỉ là lab proxies;
không đổi nhãn chúng thành INP. Các kết quả trước/sau cùng Chrome/Lighthouse, cùng native host,
mobile/desktop throttling presets, cold navigation, một sample mỗi route/device. Đây không phải
median, percentile hoặc số đo trên điện thoại cấu hình thấp thật. Phải báo phần chưa đạt.

## Build và chạy

```powershell
npm ci --prefix scripts/frontend --ignore-scripts
node scripts/build_frontend.cjs
.\scripts\start_product.ps1
```

Toolchain dev-only được pin và lock trong scripts/frontend. esbuild dùng optional platform binary;
không cần chạy package lifecycle scripts cho build này. Không có npm dependency runtime ở client.
Node chỉ cần khi build/audit, không cần trên VPS nếu copy build artifact từ CI.

FastAPI ưu tiên apps/web/dist khi index.html đã có **lúc khởi động**, nếu chưa build thì phục vụ
source như trước. Sau khi build lần đầu cần restart server. PowerShell launcher tự build khi
toolchain đã cài. Linux deployment phải build trước khi restart systemd. Không sửa dist thủ công;
mọi lần sửa source phải build lại. Dist/generated reports/node_modules không commit.

Build bundle/minify common client và CSS, giữ hai Simulator scripts tách riêng. Source HTML có
tiếng Việt mặc định ngay từ build; boot.js chọn đúng surface trước app init để giảm layout shift.
Chỉ regular font được preload; eight WOFF2 files tự host: Be Vietnam Pro400/600/700 và Nunito700, mỗi loại Latin/Vietnamese.
Conversation artwork hiển thị ở hero kể cả mobile và chat empty state; các bề mặt này dùng chung
WebP93KB, không có animation runtime engine hoặc canvas. Nội dung chính không lazy; Simulator tải khi thật sự mở.

Static assets dùng ETag/revalidation public, max-age=0; không immutable-cache file chưa có hash.
HTML, API/session/SSE và lỗi tiếp tục no-store. Caddy template nén zstd/gzip chỉ public UI paths;
không đổi streaming API. Native local đo không có Caddy nên gzip sizes là tính bằng zlib, không
phải bytes thật được nén trên wire. Phải kiểm Caddy/HTTPS trên host khi deploy.

## Lệnh kiểm tra

```powershell
node scripts/frontend/node_modules/eslint/bin/eslint.js apps/web scripts/build_frontend.cjs scripts/frontend_audit.cjs --max-warnings 0
node scripts/frontend/node_modules/typescript/bin/tsc --allowJs --checkJs --noEmit --target es2022 --lib es2022,dom --skipLibCheck apps/web/components.js
node scripts/frontend_audit.cjs after
node scripts/product_frontend_review.cjs
node scripts/product_browser_smoke.cjs
```

Browser fixture scripts cũ dùng Playwright từ local/ui-check; cài bản pin 1.65.1 vào prefix đó
nếu chưa có. Chúng không phải runtime dependencies. Audit mới dùng scripts/frontend độc lập,
không gửi POST hoặc gọi AI. Không chạy lại `before` trên code mới rồi gọi đó là baseline cũ.
Artifacts ở local/design-system-review; metrics đã đối chiếu ở báo cáo validation trong repo.

## Quy tắc bảo trì

- Màu/type/spacing dùng tokens. Giữ CSS theo trách nhiệm, không thêm file override chung ở cuối.
- Chỉ thêm dependency khi native platform không đáp ứng; đọc official docs/source/license trước.
- Chuyển động bằng CSS, có reduced-motion; không blur/WebGL. Riêng Landing theo yêu cầu user
  có ambient18s/float7s, dừng offscreen/hidden/route khác, tự bật và không có control tắt theo yêu cầu.
  Vẫn giảm motion theo hệ điều hành. Không có continuous
  JavaScript animation loop; pointer updates coalesce một rAF, chỉ ở hero/fine pointer.
- PointerSignal dùng pool8 nodes và Web Animations API, spacing>=32px và interval>=110ms,
  duration900ms; cleanup theo cùng lifecycle hero. Không phát khi con trỏ đứng yên.
- Lora italic600 chỉ cho accent heading Landing, tự host hai subsets tổng29.128 bytes;
  không thêm preload hoặc font vào composer/controls. Chưa đo lại loading/FPS/field metrics.
- Ảnh có reserved dimensions/aspect ratio, dùng WebP/AVIF, không lazy LCP content.
- Code nặng chỉ tải khi mở feature; Promise loader deduplicate và có error/retry.
- Mọi benchmark phải cùng điều kiện, lưu failure và không xóa chức năng để tăng điểm.
- Chỉ claim smooth low-end khi đã đo thiết bị thật; lab CPU/network throttling là bằng chứng giới hạn.

[Kết quả thực](../validation/UI_SYSTEM_REVIEW.md) · [Design System](DESIGN_SYSTEM.md).

Saved-HTML revision sau các số đo lab đã thêm Nunito22KB và WebP93KB, thay palette/visual.
Không áp điểm số cũ cho bản mới khi chưa đo lại. Xem SAVED_HTML_DESIGN_REVIEW.md.
