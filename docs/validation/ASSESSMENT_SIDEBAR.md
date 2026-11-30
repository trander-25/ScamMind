# Personal assessment sidebar — 2026-11-30

Yêu cầu được user đính chính: khi chat, chuyển Đánh giá sang bên phải; thông tin gọn/dễ theo dõi, không xổ xuống.
Thực hiện tiếp trên local develop, giữ các thay đổi UI trước đó; chưa commit/push/deploy.

## Implementation

- `index.html`: history trái, chat giữa, section Đánh giá trực tiếp bên phải. Bỏ wrapper
  workspace-sidebar cũ và details/summary assessment dưới composer. Giữ ID renderer/history.
- `workspace.css`: desktop ba cột history11rem/chat linh hoạt/assessment17–20rem, cuộn riêng.
  <=68rem assessment qua nút Phân tích/native dialog để giữ chat rộng; <=42rem history drawer.
  Desktop rộng không cần nút Phân tích trùng.
- `assessment.js`/`components.css`: risk/context đầu tiên, sau đó các nhóm Việc nên làm, Cách
  kiểm chứng, thông tin/dấu hiệu có căn cứ, điều cần làm rõ và nội dung đã cung cấp khi có dữ
  liệu tương ứng. Evidence hiển thị trực tiếp, không accordion; source types có nhãn VI/EN.
  Shared renderer cũng áp dụng cho assessment của Simulator. Modal mobile giữ renderer/tabs
  hiện hữu, không accordion mới.
- Không thay payload, inference, policy, session, persistence hoặc quyền đọc intelligence.
  Các nhóm chỉ xuất hiện khi state được API cấp có dữ liệu, không tự thêm findings.

## Verification thực sự đã chạy

- `node scripts/build_frontend.cjs`: đạt, dist được rebuild, không commit generated output.
- Scoped ESLint `node scripts/frontend/node_modules/eslint/bin/eslint.js apps/web/assessment.js`: đạt.
- `git diff --check`: đạt.
- Static Chrome authoring screenshots với layout fixtures tại 1440×1000, 1024×768, 820×1180,
  390×844, 320×568: không pageerror, không document overflow ngang; composer vẫn trong viewport.
  Review lại sau đính chính: ở1440 assessment x1104 nằm phải chat x208/width880; ở1024/820
  assessment dùng dialog theo breakpoint. Không details/summary trong personal-assessment. Mobile mở analysis dialog, đóng bằng Escape và mở/đóng history drawer.
  Đã xem trực tiếp ảnh desktop và mobile dialog sau khi animation hoàn tất.
- Artifacts ignored: `local/mobile-demo/assessment-review.json`, `assessment-*.png`. Fixture
  chỉ để xem bố cục, không engine/AI verdict thực và không thay runtime API bằng fake.
- Web local thật tại http://127.0.0.1:8080/protect trả200, có workspace-sidebar trong HTML mới.
  Sau đính chính đã rebuild và xem screenshot1440 mới. Không restart backend: runtime đã chọn dist từ trước, build mới cập nhật assets trong đó.
- Không chạy test suite, benchmark, live inference/SQL smoke mới hoặc SSH/VPS deployment.
  Không tuyên bố latency/quality/accessibility certification từ screenshot review.

Người dùng reload web local để nhận bundle/layout mới. Deployment public vẫn chưa cập nhật
revision UI này; quy tắc push/deploy giữ nguyên.
