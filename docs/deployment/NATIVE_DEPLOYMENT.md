# Native deployment ScamMind

**Đang chạy:** https://scammind.pacevant.live trên VPS103.77.243.59, native/systemd + Nginx,
branch main. Không Docker. [Actual deployment report](../validation/VPS_DEPLOYMENT_2026-11-30.md)
ghi source revision, SQL/AI/SSE/browser smoke và giới hạn, thay mô tả host chưa deploy trước đây.

## Quy tắc release

[Git workflow](GIT_RELEASE_WORKFLOW.md): khi user yêu cầu push, commit/push develop → merge/push main.
Không tự deploy vì branch main thay đổi. Chỉ SSH pull/rebuild/restart khi user yêu cầu deploy/redeploy.
Không cron/webhook/GitHub Actions tự cập nhật source. Main là deployment branch.

## Cấu trúc host

| Path / service | Trách nhiệm |
| --- | --- |
| /opt/scammind | Git main, source root-owned và .venv Linux |
| /opt/scammind/local | scammind-owned writable runtime directory; không raw datasets/browser artifacts |
| /opt/scammind-runtime/python | Managed CPython3.12 ngoài /root, đọc được khi ProtectHome bật |
| /opt/scammind-runtime/uv-cache | Install cache, không application data |
| /etc/scammind/runtime.env | Production environment, root:scammind0640; không admin/bootstrap/SSH credentials |
| /etc/systemd/system/scammind.service | infra/scammind.service, one worker/user scammind/resource limits |
| /etc/nginx/sites-available/scammind | infra/scammind.nginx.conf, enabled symlink |
| /etc/letsencrypt/live/scammind.pacevant.live | Certificate/private key, không copy vào repository |
| certbot.timer + renewal deploy hook | Certificate renewal và Nginx reload, không Git operations |

Runtime DSN giữ existing DB/role/verify-full; Store.connect dùng certifi CA trên Linux. DeepSeek
key/model, SESSION_SECRET, usage ledger và budget giữ nguyên. PARTNER_API_KEY được tạo riêng
backend-only, lưu local ignored .env và server environment, không đưa vào frontend. ALLOWED_HOSTS
server là scammind.pacevant.live/localhost/127.0.0.1, APP_ENV=production, DEMO_ENABLED=true,
LIVE_TEST_ENABLED=false. Runtime-generated calls vẫn chịu daily/concurrency SQL budget.

Local SSH credentials được user cho phép lưu trong ignored local/deploy/.env.vps, known_hosts
được pin sau first use. Không in/copy values vào lệnh Git hoặc docs. Không copy Windows .venv;
không cài model/Chrome/Node runtime lên VPS. Build frontend trên development host theo main revision,
chuyển dist/media qua SSH, giữ manifest/hash để đối chiếu. Dist ignored, không commit generated output.

## Cập nhật — chỉ sau yêu cầu deploy

Kiểm git status, active service/readiness và source revision trước thay đổi; không reset user diff.
Sau khi develop đã merge/push main:

```sh
cd /opt/scammind
git status --short
git pull --ff-only origin main
export UV_PYTHON_INSTALL_DIR=/opt/scammind-runtime/python
export UV_CACHE_DIR=/opt/scammind-runtime/uv-cache
uv sync --locked --extra product --no-dev --python 3.12
# Transfer matching frontend build from development host before restart.
nginx -t
systemctl restart scammind.service
```

Environment thay đổi qua private channel/sudoedit, giữ permission0640 và tách admin/SSH secrets.
Không tăng worker count khi cache/rate/task coordination còn một process. Không reset budget
hoặc DB để né lỗi/quota. Service drain tối đa125s; tránh restart khi có user turn đang chạy.
Forced kill có thể mất pending state, không được gọi đây là durable distributed queue.

## Proxy, HTTPS và CORS

API loopback127.0.0.1:8080; Uvicorn chỉ tin proxy loopback. Nginx overwrite Host/proto/client IP,
proxy_next_upstream off để không replay paid POST, timeout120s cao hơn app deadline110s.
/v1/ tắt buffering/gzip/cache để SSE truyền text ngay khi có, không proxy-batched whole response.
Static UI gzip/ETag theo cấu hình; API/errors/HTML giữ no-store từ application.

Frontend/API cùng HTTPS origin; không cần wildcard CORS. Unknown Origin mutation trả403;
cookies Secure/HttpOnly/SameSite=strict. Real partner calls server-to-server với backend key,
không mở CORS hoặc lộ key browser để giải quyết integration.

Certbot webroot tại /var/www/letsencrypt, timer enabled. Hook từ
infra/certbot-reload-nginx.sh được cài executable vào
/etc/letsencrypt/renewal-hooks/deploy/scammind-reload-nginx để process đọc certificate mới sau renewal.
TLS renewal là maintenance, không tự deploy code. Certificate hiện expires2027-02-28.

## Health và resource

```sh
systemctl status scammind.service --no-pager
curl --fail https://scammind.pacevant.live/health/live
curl --fail https://scammind.pacevant.live/health/ready
nginx -t
systemctl list-timers certbot.timer --no-pager
```

Readiness kiểm actual SQL/schema + DeepSeek /models, không inference tính phí. Xem HTTP429/503/504,
usage/concurrency ledger, persistence pending/failed và graceful recovery. Không dump request bodies,
runtime environment, API keys hoặc tokens vào log. Bounded smoke riêng, không full benchmark tự động.
Các số latency ở report là samples, không SLO. Actual VPS2vCPU/~4GB RAM; config vẫn one worker,
MemoryMax1536MiB/CPU175%, cache96sessions/target64MiB, queue6active/12waiting, SQL pool3+2.

## Website PaceVant cũ

pacevant-judge.service inactive/disabled, pacevant.live trả410. Source /opt/pacevant/current và
backup config /root/scammind-cutover-20261130T103021Z còn nguyên. Không tác động service khác.
Chỉ restore/bật lại khi được user yêu cầu; validate Nginx trước reload.

## Windows local

```powershell
uv sync --locked --extra product
./scripts/start_product.ps1
```

Local mặc định localhost8080, không thay server deployment khi chỉ chạy local/push code.
Xem [Demo guide](../DEMO_GUIDE.md) và [actual review](../validation/VPS_DEPLOYMENT_2026-11-30.md).
