# Chạy trực tiếp bằng Python/Uvicorn

Theo yêu cầu người dùng, vận hành hiện tại dùng process Python trên host. Windows local đang
phục vụ http://127.0.0.1:8080. Chưa cài service vào hệ điều hành hoặc publish domain.

## Windows local

```powershell
uv sync --locked --extra product
./scripts/start_product.ps1
```

Script chạy foreground, một worker, không reload/debug. `.env` local đã có runtime PostgreSQL,
DeepSeek Flash, APP_ENV=production và secrets cần thiết. Production validation chặn SQLite,
key trống, TLS chưa verify-full, SESSION_SECRET ngắn và dependency injection custom provider/store.
Sandbox mở công khai và dùng chung visitor/IP limits cùng ngân sách AI với Personal.
Personal Protection xử lý dữ liệu thực người dùng nhập. Scenario selector nằm trong Sandbox,
chỉ là input tổng hợp để demo. Payment execution của đối tác vẫn là simulation được gắn nhãn.

## Linux host production

Đây là cấu hình chuẩn bị, chưa cài trên hosting thực tế. Cần tài khoản hệ điều hành scammind,
source tại /opt/scammind và virtualenv tạo trên Linux bằng Python 3.12 cùng uv lockfile.
Không sao chép virtualenv Windows sang Linux. Tạo /opt/scammind/local thuộc user scammind.

Runtime environment tại /etc/scammind/runtime.env với quyền đọc giới hạn cho service user.
Chỉ cấp DATABASE_URL runtime, DEEPSEEK_API_KEY, SESSION_SECRET và các giới hạn
trong .env.example. Bootstrap/admin DSN thuộc credential provisioning riêng. ALLOWED_HOSTS phải
là JSON array có domain thực và localhost dùng health check. Giữ LIVE_TEST_ENABLED=false.
CA bundle dùng certifi theo môi trường chạy, Store.connect chuẩn hóa sslrootcert để giữ verify-full.

Sau khi chuẩn bị environment và kiểm tra DB migration, cài infra/scammind.service vào systemd.
Service dùng tài khoản giới hạn, tự restart khi process thất bại, graceful shutdown 110 giây và
timeout stop 125 giây. API chỉ bind loopback. Interactive session/task cache yêu cầu một worker.
Không tăng workers/replica trước khi có durable coordination và kiểm tra riêng.

HTTPS reverse proxy mẫu tại infra/Caddyfile. Cấu hình SCAMMIND_DOMAIN bằng domain thực, DNS trỏ
đúng host và cổng 80/443 tiếp nhận qua reverse proxy. Response header timeout 120 giây cao hơn
HTTP request deadline của app 110 giây. Forwarded headers chỉ được tin từ proxy loopback.
Không cấu hình proxy tự retry POST inference để tránh phát sinh paid calls ngoài ý muốn.
Domain/certificate/Caddy/systemd chưa được cài và kiểm tra trên host thực tế.

Nguồn hướng dẫn proxy và TLS tại [Caddy reverse_proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)
và [Automatic HTTPS](https://caddyserver.com/docs/automatic-https).

## Kiểm tra và vận hành

GET /health/live kiểm tra process. GET /health/ready kiểm tra schema SQL và model có trong
DeepSeek metadata /models, cache 60 giây, không gọi inference tính phí. Cần theo dõi readiness,
HTTP 429/503/504, usage ledger, latency và reservation còn lại. Health metadata không chứng minh
mọi inference tiếp theo sẽ thành công. User data được purge từng batch tối đa 100 expired sessions
mỗi phút trong process; expiry vẫn chặn truy cập ngay khi hết hạn. Cần đặt retention phù hợp privacy.

Trước public release cần kiểm chứng backup/restore database, cloud at-rest settings, HTTPS,
service restart, trusted proxy và thời gian phản hồi từ hosting thật. Local test hiện 22–28 giây
mỗi lượt, nên chưa xác minh SLO tương tác nhanh. Host gần database US East là quyết định triển khai
cần đo lại, chưa có bằng chứng cải thiện latency từ việc đổi region.

Read-only verification chạy `uv run --locked --extra product python scripts/check_product_runtime.py`
sau khi đặt PYTHONPATH đúng root. Report local/runtime_readiness.json, exit code khác 0 nếu runtime
checks fail. HTTP smoke scripts cũng trả exit code khác 0 khi output validation/error fallback fail.

## Interactive persistence

`INTERACTIVE_MAX_SESSIONS=128` và `INTERACTIVE_CACHE_SECONDS=300` cấu hình RAM cache có giới hạn.
Giữ TTL cache tách khỏi retention của dữ liệu trong SQL. Frontend dùng 202/polling và hiển thị
kết quả trước final save; các SQL guard vẫn phải thành công trước paid call. Shutdown bình thường
drain tasks. Forced kill có thể mất state chưa commit; đây chưa phải durable job queue. Xem
[ADR-0012](../decisions/0012-interactive-background-persistence.md) trước khi triển khai public.

## Joint streaming profile

Runtime hiện chọn ORCHESTRATION_MODE=joint, LLM_MAX_INPUT_BYTES=262144 và output 2048 tokens.
Text tối đa 64.000 ký tự/field, body 512KiB. Startup verify schema và warm ba SQL connections.
Rate limit memory 60 mutations/phút mỗi visitor/session, 600/phút mỗi IP và 20.000 keys,
reset khi restart; AI money/concurrency luôn ở SQL. Database rate backend vẫn cấu hình được.
Giữ một worker. Ngân sách daily 2000 attempts/5 USD và concurrency 8 không được bỏ giới hạn.

Browser smoke với API thật đã thấy text đầu 6,682s và hoàn tất 12,249s ở một lần đo. Chưa có SLO
hoặc load test chứng minh nhiều user đồng thời. [ADR-0013](../decisions/0013-joint-streaming-long-context.md)
và [evidence](../validation/LATENCY_AND_CONTEXT_REVIEW.md) thay thế mô tả latency profile cũ.

## Profile VPS dự kiến 2 vCPU / 3 GB

[ADR-0014](../decisions/0014-vps-cache-and-chat-experience.md) và
[VPS review](../validation/VPS_DEMO_REVIEW.md) là cấu hình mới nhất. Một Uvicorn worker,
6 active turns/12 waiting/15s queue timeout, cache payload target 64MiB và 96 sessions. SQL pool
3+2. Không tăng workers khi cache/rate backend còn local. Không cài model hoặc headless browser
trên VPS; browser tests chạy máy phát triển. Product không cần Node bundler, Redis hoặc Celery.

Template systemd đặt MemoryHigh1GiB, MemoryMax1,5GiB, CPUQuota175%, TasksMax128, MALLOC_ARENA_MAX2.
Đây là cấu hình chuẩn bị, chưa áp dụng lên VPS thật. MemoryMax có thể kill process khi vượt trần;
không coi là bảo đảm không OOM. 30GB đủ cho source/dependencies demo nhỏ khi không đặt raw datasets
hoặc browser artifacts trên VPS. Giữ retention/purge, log không chứa body và access logging tắt.

VPS ở Việt Nam/Singapore nên đi cùng PostgreSQL Singapore. Không thể che hết RTT tới US East bằng
cache vì ownership/revision/budget phải bền vững trước inference. Nếu đổi database, migrate đủ
session/replay/usage/counter và verify TLS/runtime grants/backup; không tạo DB mới rồi reset ledger.
Host/domain/TLS/service/backup và SLO thực tế cần kiểm tra trên máy được cung cấp trước public release.

## Frontend static build 30/11

Trước restart app: `npm ci --prefix scripts/frontend --ignore-scripts` và
`node scripts/build_frontend.cjs`. Có thể build trên CI rồi chuyển apps/web/dist lên VPS, không
cần Node runtime. FastAPI chọn dist nếu có index.html khi startup; source fallback vẫn hoạt động.
Không deploy stale dist sau khi sửa source. Caddy template bật zstd/gzip chỉ trên public UI paths,
API/SSE không nằm trong matcher. Static files revalidate ETag; API/HTML/errors giữ no-store.
[Performance/measurement](../frontend/PERFORMANCE.md). Caddy syntax/TLS/compression phải validate
trên host thật; local checks hiện chạy trực tiếp Uvicorn và chưa chứng minh wire compression.
