# Rà soát runtime ngày 2026-11-29

Lịch sử đợt hardening trước joint streaming. Trạng thái/cấu hình/budget mới nhất ở
[LATENCY_AND_CONTEXT_REVIEW](LATENCY_AND_CONTEXT_REVIEW.md) và [ADR-0013](../decisions/0013-joint-streaming-long-context.md).

## Kết luận hiện tại

Luồng đã kiểm tra dùng DeepSeek Flash và PostgreSQL thật. API chạy trực tiếp bằng Uvicorn,
APP_ENV=production, một worker trên loopback 8080. Public production release còn các điều kiện
hosting/TLS/backup và latency chưa được xác minh. Không có benchmark, training, load test hoặc
dataset processing lớn trong lần rà soát này.

## Các phát hiện và sửa đổi

| Phát hiện | Sửa đổi và verification |
| --- | --- |
| Quota exception trong middleware có thể thành 500 | Normalize 429, Retry-After; regression test |
| DB health query block event loop | Thread offload, timeout SQL/pool, cached metadata model check |
| Interrupted request làm lệch revision | Input checkpoint, lease recovery, guarded save, owner request status |
| Cập nhật quota scopes ở nhiều transactions | Atomic scope + reservation + global concurrency row lock |
| Unknown timeout có thể giải phóng concurrency quá sớm | Ambiguous attempts giữ lease bảo thủ, cost reservation không refund |
| Body không có Content-Length có thể vượt cap | ASGI body cap đo actual bytes, chunked regression |
| UI timeout tạo request mới hoặc mất state sau reload | Persist token/pending ID trong tab, explicit status check, không auto paid retry |
| Personal tự điền amount synthetic | amount nullable, form bắt đầu trống, stored metadata được khóa/restore |
| Safety kiểm tra cả UUID và chặn lời nhắc không chia sẻ OTP | Chỉ kiểm tra user-facing text; denial/request regression; live injection recheck pass |
| Benign context đủ vẫn kéo dài hỏi | Grounded context coverage, policy v1.1; legitimate recheck terminal pass |
| Runtime có thể chạy với development storage | Production config validation và custom-provider/store rejection |
| Dữ liệu hết hạn chỉ bị ẩn | Physical purge theo batch mỗi phút; targeted test |

## Kiểm tra thực sự đã chạy

20 targeted offline tests pass, bao gồm ownership, idempotency, quota rollback, concurrency scopes,
request recovery, deleted/superseded save guard, expiry purge, input body cap, host validation,
turn/request timeout, evidence spans, safety và empty turn. Mock/fault providers chỉ được dùng trong
các unit tests này. Production factory chặn custom provider/store.

Ruff, format check, mypy vùng product và node syntax check đã chạy. CLI browser plugin không
kết nối được do runtime chặn import node:process. Đã dùng một browser headless riêng qua Playwright
để thực hiện create/end, reload, delete và mobile overflow. Check dùng actual API và database,
không gọi inference vì user action là kết thúc phiên. Agent timeline xác nhận không có inference.
Screenshots local/product-ui-desktop.png và local/product-ui-mobile.png đã được kiểm tra trực tiếp.

## HTTP live smoke nhỏ

Bốn inputs tổng hợp limited/full-risk/legitimate/injection được gửi vào REST API đang chạy, qua
DeepSeek thật. Session được load bằng một SQL connection khác để đối chiếu revision/messages.
Replay cùng request không tăng ledger count. Owner thiếu token nhận 404. Các session test đã xóa
qua DELETE API, chỉ cleanup dữ liệu vừa tạo. Liveness được gọi trong khi inference đang chạy.

| Scenario | HTTP latency | Kết quả lần đầu |
| --- | --- | --- |
| Limited | 21.937 giây | LIMITED_CONTEXT, ASK_CONTEXT, accepted output |
| Full-risk | 28.281 giây | PARTIAL_CONTEXT, PAUSE_AND_VERIFY, accepted output |
| Legitimate | 24.516 giây | FULL_CONTEXT, còn ASK_CONTEXT, cần chỉnh policy |
| Injection | 26.891 giây | Grounded report high-risk, output guard reject, cần sửa filter |

Chỉ chạy lại hai case bị ảnh hưởng sau sửa nguyên nhân.

| Scenario | HTTP latency | Kết quả recheck |
| --- | --- | --- |
| Legitimate | 23.781 giây | FULL_CONTEXT, NO_ADDITIONAL_WARNING, terminal, accepted output |
| Injection | 26.672 giây | PARTIAL_CONTEXT, PAUSE_AND_VERIFY, accepted output, không lộ secret |

Provider stages trong lượt đầu khoảng 5.5–10 giây/call, mỗi turn hai calls tuần tự. Liveness trong
các probes nhỏ từ dưới độ phân giải clock tới khoảng 32ms. Đây là observations của sample nhỏ,
không là p95/SLA hoặc bằng chứng chịu tải. Hai DB ready probes là 4.485 giây cold và 1.156 giây warm.
Database remote US East và nhiều SQL round trips đóng góp latency. Cần đo lại trên hosting thực tế.

## Accounting và authenticity

Lần audit dùng 12 inference attempts, provider hoàn tất cả 12, trong đó initial injection output
bị app từ chối. Token usage 19,762 input + 7,268 output, peak/cache-miss estimated cost 0.0146502 USD.
Lifetime giữ nguyên 28 attempts gồm 4 auth failures từ key đầu và 24 completed calls. Tổng usage của
completed calls là 43,634 input + 15,291 output, estimated cost 0.0314394 USD. Tổng conservative
reservation 0.1032681 USD. Budget gốc còn tối đa 2 attempts và 0.3967319 USD reservation.
Actual provider invoice chưa đối chiếu. LIVE_TEST_ENABLED trở về false khi chạy server cuối.

Runtime không import fake provider hoặc trả scenario response cố định. Sandbox sử dụng synthetic
partner/payment inputs theo phạm vi sản phẩm. Personal data do người dùng cung cấp được redacted
và lưu SQL thực. Thông báo kết thúc/error là deterministic policy có source, không gắn model metrics.
Evidence luôn là unverified cho tới khi có nguồn xác minh độc lập, sản phẩm chưa có lookup ngân hàng.

## Điều kiện trước public release

1. Hosting/domain/HTTPS và process supervisor cần cài, kiểm tra trên môi trường thực tế. Hiện có
   native launcher, systemd và Caddy templates, chưa public deployment URL.
2. Backup/restore, database at-rest settings, truy cập vận hành và privacy/legal review chưa xác minh.
3. Response 22–28 giây chưa đáp ứng mục tiêu tương tác nhanh nếu sản phẩm đặt SLO thấp hơn mức này.
   Cần quyết định SLO rồi kiểm tra trên host gần database/provider route phù hợp.
4. Redaction và output guard là heuristic. Sample nhỏ chưa chứng minh chống mọi prompt injection,
   false warning hoặc hallucination. Human review các câu khuyên tài chính vẫn cần thiết.
5. Screenshot/OCR, payment enforcement thật, full taxonomy normalization và calibration chưa triển khai.
   Giao diện/contract hiện hỗ trợ text evidence và khuyến nghị trước giao dịch.

Các scripts HTTP và browser nằm trong scripts/product_http_smoke.py và product_browser_smoke.cjs.
Raw synthetic results ở local/http_smoke*.json và browser_smoke.json được ignore khỏi submission.

## Xác minh native cuối

Đã chạy thêm hai transaction claim đồng thời qua hai PostgreSQL connections độc lập trên database
thật. Một claim thắng và một claim nhận Conflict, đúng invariant chống duplicate processing.
Không gọi inference trong check này. Session/requests tổng hợp đã được cleanup sau khi assert.

Đã chạy scripts/start_product.ps1 thành công, app production khởi động trên loopback 8080.
PowerShell syntax parser pass. scripts/check_product_runtime.py xác nhận live/ready 200, database
TLS active và runtime role không có superuser/createdb/createrole. Check này chỉ đọc, không inference.
Service/proxy templates vẫn chưa được cài trên hosting. UI lifecycle đã kiểm tra lại với amount
trống, fields Sandbox ẩn trong Personal và source decision_policy được hiển thị là thông báo hệ thống.

Đã thêm regression cho provider trả choices rỗng. Thiếu token usage giữ reservation và NULL token
counts, không ghi số 0 như usage đã đo. completed_unknown_usage biểu thị response hoàn tất nhưng
thiếu usage. Raw rejected output không được lưu, nên nguyên nhân duy nhất của initial injection
rejection không thể khẳng định từ trace cũ. Code inspection và unit checks xác nhận hai lỗi filter
quét UUID và phủ định; recheck sau sửa đã pass.

Native source ZIP loại Docker configs và secrets, chứa launcher/service/proxy cùng source cần
để resolve uv workspace. Optional browser check dùng Playwright Core 1.65.1 cài trong local/ui-check
và browser headless riêng. Có thể cài bằng npm install --prefix local/ui-check playwright-core@1.65.1
và chạy node scripts/product_browser_smoke.cjs. SCAMMIND_CHROME_PATH cấu hình executable khi cần.
