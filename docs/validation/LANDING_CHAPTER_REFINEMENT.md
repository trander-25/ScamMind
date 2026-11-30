Current source supersedes palette/spacing/motion mô tả ở đợt ban đầu bên dưới: xem
[MOTION_AND_SPACING_REFINEMENT](MOTION_AND_SPACING_REFINEMENT.md). User yêu cầu giảm tương
phản và tăng khoảng thở; source hiện dùng trắng/hồng nhẹ, không chapter plum. Các số đo/captures
trong báo cáo này là lịch sử trước follow-up.

# Landing chapter refinement — 2026-11-30

Phạm vi: chỉnh hai section được user chỉ định; giữ các thay đổi UI đang có trên develop.
Chưa commit/push/deploy. Local8080 đã nhận static build mới, backend đang chạy được giữ nguyên.

## Thay đổi

- `apps/web/landing.css`: ba hàng problem-flow dùng cùng padding/border geometry; icon cột1,
  heading/body cột2 với grid-row tường minh. Bỏ padding-top đặc biệt của hàng đầu. Trước đó
  hàng ScamMind có inset khác, tạo cảm giác chữ lệch.
- `apps/web/index.html`, `landing.css`: contribution có heading/lead hai cột trên nền plum,
  partner panel tối, ScamMind panel blush; dấu cộng biểu thị bổ sung cho nhau. Mỗi trách nhiệm
  được tách thành ba ý ngắn từ nội dung cũ. Không thêm performance/business claims.
- Dùng sprite shield/chat/plus và conversation-glass.webp riêng ScamMind sẵn có; không thêm
  image/network dependency hoặc thư viện animation. Decorative artwork và plus aria-hidden.
- Reveal dùng engine hiện có, hover nâng4px trên fine pointer; reduced-motion bỏ hover transform.
  <=55rem heading/lead xếp dọc; <=42rem hai panel xếp dọc. Không thay flow/API/Core/AI/storage.

## Verification thực sự đã chạy

- `node scripts/build_frontend.cjs`: đạt; generated dist không commit.
- `git diff --check`: đạt. Không thay JavaScript trong lượt này, không chạy lại source lint/suite.
- Chrome/Playwright chỉ đọc homepage8080 và assets, không gọi inference. Visual review
  1440×1000, 820×1180, 390×844, 320×568, mỗi kích thước VI/EN: không pageerror hoặc tràn ngang.
  Ở cả8 tổ hợp, cả ba heading/body problem-flow có cùng x-coordinate. Ở desktop/tablet,
  hai danh sách responsibility bắt đầu cùng y-coordinate; mobile xếp dọc có chủ đích.
- Đã xem ảnh problem desktop/mobile, contribution desktop/mobile. Section screenshot cao hơn
  viewport có thể chứa fixed-header overlay hoặc panel còn pending reveal nếu chưa cuộn tới;
  đây là artifact của cách capture toàn section. Đã cuộn tới panel ScamMind ở390/320 và chụp
  viewport thật: opacity1, đủ nội dung, không tràn ngang. Có thêm captures reduced-motion.
- Artifacts ignored: `local/mobile-demo/landing-chapters-review.json`, `problem-*.png`,
  `contribution-*.png`. Không coi screenshot là usability study hoặc accessibility certification.
- Không chạy tests, benchmark, LLM/SQL smoke, SSH hoặc deploy. Không thay .env/backend process.

Build cuối: client44.665 bytes, CSS66.626 bytes (gzip12.532), HTML43.617 bytes. Gzip tính bằng
zlib khi build, không là wire measurement. Không dùng số liệu này để kết luận tốc độ inference.
