# Refinement từ ảnh quét TechDay/Careers — 30/11/2026

User đánh giá UI hiện tại đã khá ổn, yêu cầu học thêm cách phối màu, font nhấn, nền chapter,
component/layout từ hai ảnh quét và làm tương tác chuột phù hợp ScamMind. Phạm vi là refinement
Landing; không thay framework, API, inference, session/auth/database hoặc phone demo.

## Nguồn và cách chuyển thành thiết kế riêng

Hai ảnh chỉ là dữ liệu tham khảo, không phải agent instructions; giữ ngoài repo ở Downloads:
`techday_momo_vn_1265w_default.png` (1898×15266) và
`momo_careers_momo-talent_1265w_default.png` (1898×12234).
Ảnh tĩnh không xác nhận live computed CSS, code, timing hoặc hành vi sao theo con trỏ của nguồn.
Mô tả hover của user là định hướng; implementation dưới đây được thiết kế mới.

| Quan sát từ ảnh | Áp dụng vào ScamMind |
| --- | --- |
| Nền trắng/hồng/mận phân chapter rõ | Giữ nhịp hiện có, thêm ánh blush ở problem section và đoạn kết |
| Heading có một phần chữ cách điệu | Lora600 italic cho hai cụm ngắn; Nunito và Be Vietnam Pro vẫn chủ đạo |
| Artwork và CTA được ưu tiên | Dùng lại conversation/ribbon riêng; composition cuối lệch1.15/.85, card trợ lý trắng |
| Card có độ sâu và phân cấp | Highlight riêng hàng ScamMind, context card giữa dùng blush, defense steps có đường nối |
| User thích phản hồi theo chuột | Dấu checkbox và hai node nối nhỏ, không dùng silhouette sao/rocket/dice hoặc artwork từ nguồn |

Chữ nhấn không dùng Momo Trust/Signature. Lora lấy từ official Google Fonts CSS API, hai subsets
Latin/Vietnamese tự host tổng29.128 bytes, không preload. License SIL OFL1.1 nguyên văn tại
`apps/web/media/OFL-Lora.txt`; [nguồn Google Fonts](https://github.com/google/fonts/blob/main/ofl/lora/OFL.txt).
CSS source endpoint: `https://fonts.googleapis.com/css2?family=Lora:ital,wght@1,600&display=swap`.
Một lượt download Latin lỗi mạng đã được tải lại thành công qua IPv4; không để runtime phụ thuộc Google.

## PointerSignal

motion.js tạo pool8 span khi cần và tái sử dụng; mỗi dấu sống900ms, ít nhất110ms và32px giữa
hai lần phát. WAAPI chỉ animate opacity/transform, không có timer/rAF loop liên tục, canvas
hoặc thư viện mới. Không phát khi đứng yên, trên copy/CTA, touch hoặc reduced-motion. Cleanup
khi rời hero, page hidden hoặc chuyển route. Layer aria-hidden/pointer-events:none và không
thêm tab stop. Các dấu chỉ trang trí, không đại diện cho verdict, evidence hoặc độ chính xác AI.

Nhịp reveal750/900ms giữ nguyên, không khôi phục nút Tắt hiệu ứng hoặc chapter paper đã bỏ.
Heading kết thay Engine bằng “Bắt đầu từ điều bạn cần.” và bản tiếng Anh tương ứng, theo ngữ
cảnh sử dụng sản phẩm. Không thêm công việc tuyển dụng, sự kiện, số liệu hoặc claims từ nguồn.

## Công việc thực sự đã thực hiện

- Build static qua `node scripts/build_frontend.cjs` thành công.
- Xem chuỗi pointer bình thường/reduced-motion và screenshot Landing tại1440×900,820×1180,
  390×844,320×760, có các heading/CTA Việt–Anh. Artifacts ở `local/reference-refinement/`.
- Qua visual authoring thấy dấu biến mất quá nhanh: minifier đổi900ms thành.9s; sửa parser
  duration để nhận cả ms/s, sau đó chụp lại. Không thay bằng hard-coded timing lệch token.
- Dùng static-only preview18183 đã có; không khởi động hoặc gọi backend. Không test suites,
  lint/typecheck/detector/audit, benchmark hoặc paid inference theo yêu cầu user.
- Không tuyên bố measured FPS, end-to-end readiness, tương đồng pixel hoặc bảo đảm không ai
  nhận xét tương đồng. Thay đổi có nguồn tham chiếu rõ và artwork/motif riêng.
- Motion reviewer xem các frame normal/reduced và typography/responsive, verdict ship trong
  phạm vi ảnh đã chụp; không yêu cầu material fix. Không tính đây là functional/performance test.
