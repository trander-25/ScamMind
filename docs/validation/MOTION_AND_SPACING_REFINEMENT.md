# Motion và spacing refinement — 2026-11-30

Thực hiện liên tiếp hai yêu cầu: thêm hover/background chuyển động, sau đó nới bố cục và giảm
các mảng tương phản sát nhau. Source local develop, chưa commit/push/deploy. Web8080 nhận build
mới; backend process/.env/API/Core được giữ nguyên.

## Behavior hiện tại

- Problem/contribution thêm data-ambient; tái sử dụng observer hiện có trong motion.js. Nền
  hồng drift chậm, artwork conversation-glass dịch/xoay nhẹ, connector pulse nhẹ. Pause khi
  section ngoài viewport, tab hidden hoặc route khác; reduced-motion tắt animation.
- Fine-pointer hover: comparison panel nâng3px, icon xoay nhẹ, glint đi qua một lượt và dấu
  cộng đổi tint. Ba hàng problem đổi nền/border nhẹ, chữ giữ đúng grid đã căn.
- Section spacing dùng token clamp4.5rem/8vw/7.5rem; mobile3.5–4.5rem. Comparison cách nhau
  64–112px trên desktop; cách dọc24px mobile. Tăng khoảng heading→comparison lên64px.
- Contribution chuyển nền plum sang white–blush–white, partner panel trắng, human panel blush;
  màu text theo ink/muted/brand-dark. Artwork opacity4,5%, lớp wash dùng pink nhẹ.
- Hai Experience cards chuyển sang trắng/hồng thay cặp tối/sáng, gap40px desktop/24px mobile.
  CTA vẫn magenta với chữ/icon cùng màu rõ. Hero/defense loop giữ bản sắc hiện có.
- Không đổi nội dung nghiệp vụ, control, state hoặc request. Không thêm JavaScript/library/
  assets; HTML/CSS/tokens là phạm vi source. Animation chỉ trang trí, không che hit targets.

## Verification thực sự đã chạy

- `node scripts/build_frontend.cjs`: đạt; dist không commit.
- `git diff --check`: đạt; không thay JavaScript nên không chạy lại ESLint/test suite.
- Review đầu của motion tại1440/390/320: ambient running khi nhìn thấy, reduced-motion
  animation none, rời Home không còn data-ambient-active; desktop hover icon có transform.
  Palette/spacing sau đó được chỉnh theo steering mới, không dùng ảnh đầu làm final visual.
- Review cuối1440×1000, 820×1180, 390×844, 320×568: không pageerror/document overflow ngang;
  ambient running khi nhìn thấy, reduced-motion none. Desktop hover icon transform như dự
  kiến, mobile không tự áp fine-pointer hover. Đã xem ảnh comparison desktop/mobile và Experience.
- Cropped section screenshots kích hoạt các child reveal trước khi chụp và tạm ẩn fixed header
  trong authoring page để header không phủ ảnh crop; source/runtime header vẫn giữ nguyên.
- Artifacts ignored: `local/mobile-demo/hover-motion-review.json`, `soft-motion-review.json`,
  `soft-contribution-*.png`, `soft-experiences-*.png`. Chỉ đọc homepage/assets local, không gọi
  inference/SQL smoke/benchmark hoặc SSH. Không đo FPS, INP, CPU hay field usability.

Build cuối: CSS68.931 bytes/gzip12.801; common JS44.665 bytes giữ nguyên, HTML43.643 bytes.
Gzip tính bằng zlib, không là số đo truyền mạng. Không tuyên bố SLO từ visual review.
