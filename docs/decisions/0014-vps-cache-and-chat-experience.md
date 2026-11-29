# ADR-0014 — Native VPS cache và trải nghiệm chat

Ngày 29/11/2026. Status Accepted theo yêu cầu trực tiếp, triển khai trên develop sau snapshot main.

## Context

VPS dự kiến 2 vCPU, RAM 3 GB, disk 30 GB, network 200 Mbps. Inference chạy trên DeepSeek,
database dùng PostgreSQL bên ngoài. Ngân sách RAM và số việc đang chờ cần có giới hạn rõ.
User yêu cầu bớt database round trips, chat đọc dễ, follow-up thích ứng và bỏ nút report.

## Decision

- Cache immutable prompt/schema và giữ prefix ổn định; không cache verdict chung giữa người dùng.
- Cache phiên có owner token/retention, payload budget và TTL; chỉ giữ ít replay results gần nhất
  trong RAM, lịch sử/replay đã commit vẫn nằm ở SQL. Không bỏ output chưa commit để đạt cache cap.
- Claim revision/request và input checkpoint trong cùng SQL transaction; giữ ownership, budget,
  request replay, recovery lease và final guarded save. Usage settlement/final save vẫn chạy nền.
- Một worker native, pool SQL và HTTP nhỏ; giới hạn active turns, waiting queue và thời gian đợi.
  Quá tải phải phản hồi rõ, giữ input và không tự retry paid inference.
- Response có follow-up questions do model sinh trong cùng call; không thêm inference chỉ để tạo
  chips. Câu trả lời ngắn, paragraph/bullet và emphasis nhẹ được render bằng DOM an toàn.
- Joint input của lượt tiếp theo gồm previous_assessment cùng phiên để giữ structured context.
  Memory không là verified truth; evidence/correction hiện tại vẫn quyết định và phải validate.
- Policy terminal thể hiện kết luận kiểm tra giao dịch, không tự đóng personal chat. User vẫn
  được hỏi tiếp; end/decline/turn cap mới kết thúc session. Simulator đọc decision.terminal riêng.
- Bỏ entry Ghi lại sự việc; giữ compatibility cho dữ liệu report cũ và API outcome.
- Be Vietnam Pro tự host với medium/semibold cho Việt/Anh, không sao chép font độc quyền MoMo.

## Grounding và safety boundary sau evaluation

Core observed facts/risk signals/context coverage sai nguồn tiếp tục bị từ chối. Optional
manipulation hypothesis không có quote được quarantine và audit, không đi vào policy. Adapter
case-only chỉ thay bằng source span thật khi có đúng một match trong đúng evidence ID; không
semantic/fuzzy repair. Điều này supersede quy tắc không sửa excerpt/drop finding tuyệt đối ở
ADR-0013 cho hai trường hợp hẹp trên. Hàm grounded mặc định vẫn strict, research code giữ nguyên.

Safety checks từng field riêng, nhận biết negation trong ngoặc và past-disclosure questions;
OTP/PIN dùng word boundary để không chặn hoặc redact nhầm shipping/opinion trong tiếng Anh.
Không dùng câu phủ định ở một field để bỏ qua kiểm tra credential request ở field khác.

## Verification và phạm vi

Targeted tests cho atomic checkpoint/replay, cache isolation/eviction, admission/recovery, follow-up
schema và safe renderer. Nhóm live development/holdout nhỏ được tách rõ, báo cả failures và
timings; không đổi expected outcomes để ép pass, không gọi đây là tái lập paper performance.
Nguồn metrics và actual evidence được ghi trong docs/validation/VPS_DEMO_REVIEW.md.

User cho phép tiếp tục API thật; đợt này dùng cap cụ thể cho smoke và ghi ledger, không reset lịch sử.
Hosting thật chưa được cung cấp để deploy. Systemd/resource profile là cấu hình chuẩn bị, chưa
chứng minh SLO trên VPS thực. Không chạy Docker hoặc benchmark/load test lớn.
