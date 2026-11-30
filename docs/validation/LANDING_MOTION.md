# Tương tác và chuyển động trang chủ — 30/11/2026

Đây là đợt motion trước. User sau đó yêu cầu bỏ control Tắt/Bật hiệu ứng, để tự bật;
implementation hiện hành và viewport phone tại [Product surface](PRODUCT_SURFACE.md).

Yêu cầu: tăng hover/background động, chỉ sửa UI, không chạy test; cập nhật sau đó bỏ icon video.
User tiếp tục yêu cầu reveal khi cuộn lâu hơn một chút: opacity600→750ms, transform700→900ms,
easing riêng giảm độ lao nhanh lúc đầu; giữ hover/button140–220ms và group delay70/140ms.
Giữ visual authority saved HTML revision, artwork conversation riêng, palette và typography.
Áp dụng playbook animate của skill impeccable; không chạy mechanical detector hoặc test/audit
theo yêu cầu trực tiếp của user. Không thêm thư viện hoặc media asset.

## Đã triển khai

| Bề mặt | Hiệu ứng |
| --- | --- |
| Hero | Ambient hồng di chuyển chậm, artwork float, artwork/ring dịch theo chuột tối đa12×8px |
| Context section | Ambient nền, card hover tint/full border, heading nhích2px, CTA nhích4px và underline |
| Problem flow | Icon dịch/đổi màu khi hover, nội dung giữ bố cục |
| Defense loop | Nền ambient, hover đổi surface/viền/số, một lượt ánh sáng lướt |
| Experience | Hover/focus-within đổi ánh sáng, hover icon xoay nhẹ, button phản hồi sweep/arrow |
| Background control | Chữ Tắt/Bật hiệu ứng, tiếng Anh tương ứng; không icon video/play/pause |

Các target giữ nguyên vị trí, chỉ material hoặc nội dung bên trong chuyển động. Không biến
informational card thành nút giả. Focus ring/keyboard navigation và route callbacks giữ nguyên.
Hover mới giới hạn fine pointer; touch không bị gắn hover transform. Reduced-motion tắt spatial
motion, vẫn có phản hồi màu/viền; background control ẩn khi hệ điều hành đã giảm motion.

CSS dùng tokens duration ambient18s, float7s, glint800ms và pointer650ms. Gradient dựng tĩnh
trên pseudo-element, animate transform/opacity; không animate layout hoặc gradient-position.
IntersectionObserver dừng background khi ra viewport; visibilitychange/route dừng phần không
đang xem. Pointermove coalesce tối đa một rAF chờ, không có vòng lặp JS liên tục. Người dùng
có thể dừng nền bằng control chữ; lựa chọn giữ trong bộ nhớ trang, không ghi database.

## Công việc thực sự đã thực hiện

- Build static qua `node scripts/build_frontend.cjs` thành công.
- Chụp chuỗi trước/đầu/giữa/sau/exit của hover card và hero pointer ở normal/reduced-motion,
  cùng viewport1440×900; xem thêm tablet820×1180 và touch mobile390×844.
- Sửa qua visual review: đổi thanh sát đáy card thành underline ngay dưới CTA; bỏ hai glyphs
  play/pause, đổi control thành chữ theo yêu cầu mới.
- Artifacts authoring tại `local/landing-motion/`, không commit.
- Cập nhật selector hover trong script fixture hiện có sang heading bên trong card; chưa chạy script.
- Motion reviewer xem chuỗi frame hai lượt: yêu cầu bỏ thanh đáy card ở lượt đầu, xác nhận
  underline CTA/control chữ và reveal750/900ms phù hợp ở lượt sau. Verdict ship chỉ trong
  phạm vi visual evidence; không phải kết quả functional/performance test.
- Không chạy unit/browser test suites, lint/typecheck, detector, audit, benchmark hoặc AI inference.
  Không đo FPS hoặc tuyên bố production performance từ các frame ảnh rời.

Native launcher đã thử nhưng dừng ở startup vì PostgreSQL connection timeout. Không chỉnh
backend, database, credentials hoặc chuyển sang fake provider. Để xem UI, dùng static-only
authoring preview port18183, chỉ phục vụ build và không cung cấp API/fake responses. Preview
không đại diện trạng thái hoạt động end-to-end của sản phẩm. Port8081 bị chiếm nên không dùng.
Các lỗi môi trường này không được tính là kết quả test UI. Public host/thiết bị thật, nhịp toàn
chu kỳ và regression suite chưa được kiểm chứng trong lượt chỉ chỉnh giao diện này.
