# ADR-0012 — Interactive processing và background persistence

Ngày 29/11/2026. Status Accepted theo yêu cầu trực tiếp của người dùng.

Inference/transport được cập nhật bởi [ADR-0013](0013-joint-streaming-long-context.md).
Các phần ownership, deferred persistence và single-worker lifecycle vẫn áp dụng.

## Context

Luồng chat trước chờ tạo session và final snapshot trong database trước khi UI nhận kết quả.
Người dùng yêu cầu tin nhắn, phiên và trạng thái xử lý xuất hiện ngay, đồng thời giao diện
Personal chỉ có một ô chat. Quyền sở hữu, request replay và ngân sách AI vẫn phải được giữ.

## Decision

Frontend hiển thị tin nhắn và mục lịch sử tạm ngay khi gửi. `Prefer: respond-async` chọn
luồng 202. Máy chủ cấp ID/owner token, giữ state trong cache của một worker và theo dõi task
tạo session. Messages, evidence và outcome được tiếp nhận thành task có request_id. Client
poll GET `/requests/{id}` mỗi 400 ms, nhận structured result ngay khi Engine hoàn tất model
và policy, trước khi final snapshot/replay response được ghi xong. Đây là polling kết quả
hoàn chỉnh, chưa có token streaming.

`InteractiveSessions` tại apps/api/interactive.py quản lý task và quyền truy cập cache.
Engine cung cấp callback `on_result`; không import apps. Store vẫn là nơi lưu dữ liệu bền vững.
Client không dùng Prefer giữ hành vi 201/200 và chờ final save. API `/v1/analyze` giữ luồng cũ.

SQL session creation, atomic claim, input checkpoint và ngân sách của từng inference phải
thành công trước paid call. Chúng chạy trong background job của server nhưng là các bước
tuần tự bắt buộc để bảo toàn ownership/recovery/quota. Không gọi model khi session chưa có
trong SQL hoặc chưa giữ chỗ ngân sách. Final save được tách khỏi thời gian chờ câu trả lời.

Lượt tiếp theo có thể được tiếp nhận sau khi kết quả lượt trước xuất hiện, nhưng task phải
chờ lần ghi trước hoàn tất. Cùng request_id và fingerprint trả lại kết quả đang có. Nội dung
khác với key cũ bị từ chối. Reload tự kiểm tra request đã gửi, không tự gọi lại inference.
Lỗi persistence được báo riêng; UI không tuyên bố đã lưu thành công chỉ vì đã có kết quả.
Xóa phiên chờ các task của phiên kết thúc rồi xóa SQL, tránh task tạo lại dữ liệu sau deletion.
Graceful shutdown drain các task trước khi đóng provider/connection pool.

## Configuration và phạm vi vận hành

- Một process Uvicorn, một worker như start_product.ps1 và systemd template hiện tại.
- `INTERACTIVE_MAX_SESSIONS=128` giới hạn số session giữ trong bộ nhớ. Cache đầy sẽ bỏ
  session đã lưu xong trước; nếu toàn bộ đang pending thì trả 429.
- `INTERACTIVE_CACHE_SECONDS=300` là TTL sau hoạt động. Cache không kéo dài SQL retention.
  Token sai, session đang xóa hoặc hết thời gian retention vẫn bị từ chối.
- Cache hết hạn chỉ được dọn khi task hoàn tất. State đã commit đọc lại từ database.
- Kết quả hoàn chỉnh có `persistence=pending|saved|failed`. Client kiểm tra lần ghi pending
  trong tối đa 30 giây; lỗi hoặc quá hạn hiện thông báo chưa đồng bộ.

## Consequences và giới hạn

UI có phản hồi ngay khi thao tác và không chờ final database save để hiển thị câu trả lời.
Số inference và thuật toán AI giữ nguyên. Thay đổi này chưa chứng minh model chạy nhanh hơn;
độ trễ paid inference trước đây vẫn cần đo lại trên deployment host.

Cache và hàng đợi task nằm trong RAM. Forced process kill trước initial commit có thể mất
phiên đã tiếp nhận; trước final commit có thể mất câu trả lời chưa lưu. Input đã checkpoint
vẫn dùng recovery lease hiện có sau restart. Không tự retry paid inference. Graceful shutdown
giảm rủi ro này nhưng không bảo đảm durable queue khi host bị sự cố.

Không tăng workers hoặc chạy nhiều replica với cơ chế này. Muốn triển khai nhiều worker cần
durable job coordination/outbox và đánh giá riêng. Database outage ở bước guard vẫn chặn
paid call; lỗi final save giữ câu trả lời trong cache đến TTL và báo người dùng.

## Alternatives

Chờ tất cả write giữ persistence đơn giản nhưng giữ nguyên thời gian chờ trước đây. Durable
queue/outbox hỗ trợ nhiều process và crash recovery tốt hơn, cần transaction/job lifecycle
và hạ tầng ngoài phạm vi thay đổi hiện tại. Thiết kế hiện tại phù hợp native demo một worker.

## Verification

Targeted tests chặn create/final save bằng events để chứng minh 202 và kết quả được trả trước
khi write được giải phóng. Kiểm tra sequencing, owner token, retention, replay sau cache miss,
modified key và lỗi final save. Browser suite dùng API fixtures cho UI; smoke PostgreSQL thật
chỉ tạo/ghi outcome/đọc/xóa, không phát sinh inference.

[API contract](../api/API_CONTRACT.md) · [Frontend](../architecture/FRONTEND.md)
