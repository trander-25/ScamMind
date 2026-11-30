# Native VPS deployment — 2026-11-30

Public URL: **https://scammind.pacevant.live**. VPS103.77.243.59. Deployed source/main commit
`e98c80333cbcb49141a01cd898f52a95de19d6a6`; final documentation/renew-hook commit follows it.
Application behavior validated below belongs to this source revision. No Docker or model server.

## Git và authorization

User yêu cầu commit/push develop, merge/push main và deploy main lần này; đồng thời cho phép
SSH/admin, sử dụng/copy `.env` và tắt web PaceVant cũ. Đã push source commit lên cả hai branches,
VPS clone trực tiếp GitHub main. Source/dependencies pinned bằng Git + uv.lock. UI build trên
máy phát triển rồi chuyển artifact đúng source; không cài Node/Chrome lên VPS.

Quy tắc lâu dài tại AGENTS.md và GIT_RELEASE_WORKFLOW: push develop → merge/push main;
**không auto-deploy khi push**, chỉ SSH pull/restart khi user yêu cầu deploy/redeploy rõ ràng.
Cert renewal và systemd restart-on-failure không pull hoặc cập nhật source.

## Host và service thực tế

| Thành phần | Trạng thái đo/kiểm tra |
| --- | --- |
| OS/resource | Ubuntu22.04,2vCPU,3923MiB RAM,50GB root volume;39GB available lúc kiểm tra |
| Source | /opt/scammind, branch main, root-owned read-only với service |
| Python | CPython3.12.14, uv0.12.10; uv sync --locked --extra product --no-dev |
| Runtime | scammind.service, user/group scammind, enabled/active; một Uvicorn worker, loopback8080 |
| Resource guards | CPUQuota175%, MemoryHigh1GiB/MemoryMax1536MiB, existing bounded cache/queue/SQL budget |
| Runtime environment | /etc/scammind/runtime.env, root:scammind0640, APP_ENV=production |
| Proxy | Nginx hiện hữu; infra/scammind.nginx.conf; Origin/Host/proto forwarding, no upstream POST retry |
| SSE | /v1/ proxy_buffering off/gzip off; streaming thực nhận được qua public HTTPS |
| TLS | Let's Encrypt CN=scammind.pacevant.live, expires2027-02-28; certbot.timer enabled |
| Renewal hook | /etc/letsencrypt/renewal-hooks/deploy/scammind-reload-nginx; syntax checked; nginx -t/reload on successful renewal |
| Database | Existing SQL service, TLS verified, runtime role không superuser/create-role/create-db |
| AI | Existing DeepSeek flash/key, real inference, no fake provider; model/pricing/budget không đổi |
| Partner API | Backend-only integration key generated privately in ignored local.env and deployed; authenticated routes verified |
| Memory | Sau smoke/restart MemoryCurrent68583424B ≈65.4MiB, NRestarts0; đây là sample nghỉ, không load benchmark |

Bootstrap/admin DSN và SSH credentials không đưa vào service environment. Local secrets vẫn ignored;
SSH access ở local/deploy/.env.vps và pinned known_hosts, không credentials trong Git URL/source/log.
Operator stage env trên host được chuyển qua SFTP0600 rồi cài0640 cho runtime. Không reset usage,
counters, sessions hoặc reprovision DB. Daily budget/queue/cache/rate guards hiện hữu giữ nguyên.

Frontend/API cùng https origin nên không cần wildcard CORS. Uvicorn chỉ tin forwarded headers từ
proxy loopback; Nginx ghi đè Host/proto/client IP. Cross-origin mutation có Origin lạ trả403;
Secure/HttpOnly/SameSite=strict cookie đã kiểm. Real partner gọi API từ backend với key riêng,
không đặt key vào browser hoặc mở Access-Control-Allow-Origin:* để tích hợp.

## Cutover website cũ

`pacevant-judge.service` stop và disable; port8000 không còn listener. Nginx pacevant.live trả
HTTP410, không phục vụ frontend cũ. Không xóa source/venv/database hoặc service unit cũ.
Backup private tại `/root/scammind-cutover-20261130T103021Z`, chứa original Nginx config/service unit.
Source cũ giữ tại `/opt/pacevant/current`. Nginx tiếp tục phục vụ ScamMind và TLS.

## Checks đã chạy — bounded, real runtime

1. systemd-analyze verify; nginx -t nhiều lần quanh từng config change; certificate issuance;
   liveness/readiness public và loopback. Sau graceful restart vẫn readiness database/AI ready.
2. SQL read-only audit: TLS true, runtime privileges false. Không đọc/in user transcripts khác.
3. HTTP diagnostic28 checks đạt qua public HTTPS: bốn routes, readiness, old-site410, consent422,
   cross-origin403, normal/optional-screen zero-AI routing, mock outcome, skip không bypass block,
   signed-receipt tamper409, partner auth401/valid key, partner session/zero-call stop, secure
   cookie, replay same revision, risky pause, immutable partner block, wrong owner404,
   post-AI block và normal no-extra-interview. Synthetic sessions được xóa bằng owner API.
4. Browser diagnostic8 checks đạt, không API mocks: consent chặn call trước đồng ý, Enter một
   inference request, final response hợp lệ, ASK_CONTEXT một material question, reload history,
   UI delete, Simulator normal complete không inference, không JavaScript pageerror.
5. Đã xem actual public screenshots Personal desktop và normal outcome mobile. PNG và raw
   diagnostic reports chỉ ở ignored local/deploy, không commit tokens hoặc full private state.

## Small inference observations

| Synthetic input | Final action | First text | Final response | Persistence |
| --- | --- | --- | --- | --- |
| Official impersonation + urgency/secrecy, partner blocked | PAUSE_AND_VERIFY; block unchanged |5.969s|11.860s|saved |
| Meal payment to known friend, user initiated | NO_ADDITIONAL_WARNING, không forced question |7.281s|12.156s|saved |
| New acquaintance payment, purpose missing, real browser | ASK_CONTEXT / context_acquisition |6.314s|Không ghi riêng full duration|Reload history và delete đạt |

Tổng **4 provider attempts mới**, tất cả completed:2 HTTP samples,1 browser capture bị lỗi
collector và1 browser run hoàn chỉnh. SQL usage rows tăng đúng4; settled estimated cost delta
**0.0105189USD** theo giá cấu hình ứng dụng, không phải invoice. Existing lifetime live-test
counter/legacy reservations không reset hoặc đổi trạng thái. Không tính replay/normal screen
thành inference. Không model quality benchmark, recall/accuracy score hoặc cognitive study.

Hai lỗi tooling được ghi rõ: Python Windows console không in được Unicode ở bước báo cáo cuối
HTTP script; JSON đã lưu có28 checks passed và không cleanup errors, được đọc/kiểm lại không gọi AI.
Chrome Network.getResponseBody không giữ body của SSE đã cancel ở collector browser đầu tiên;
không phải lỗi app. Collector chuyển sang GET owner state để thu kết quả; lần browser tiếp theo
đạt8 checks. Một session synthetic bị bỏ lại từ collector đầu được tìm bằng exact diagnostic text,
xác minh completed ASK_CONTEXT rồi xóa qua Store.remove; usage giữ lại. Final session count bằng
baseline trước deployment smoke, không xóa session khác. Không hide/retry model validation failures.

## Giới hạn và vận hành

Chưa full suite, load/concurrency benchmark, human cognitive evaluation, database backup/restore
drill hoặc partner multi-tenant/delegated authorization. Shared key hiện là boundary tối thiểu.
Renewal timer/hook đã cấu hình, chưa chạy staging dry-run renewal. Model/regex/policy vẫn có
giới hạn ngữ nghĩa;3 samples không chứng minh accuracy, prevented fraud hoặc high-load SLO.
Metadata readiness không bảo đảm mọi request model tương lai; billing/rate/deadlines vẫn áp dụng.

Rollback website cũ chỉ khi được user yêu cầu: restore original Nginx config từ backup, nginx -t,
start/enable pacevant-judge rồi reload Nginx. Không xóa deployment ScamMind để rollback.
Rollback ScamMind cần release source + matching dist + dependency lock, không reset DB/counters.
Xem native runbook cho cập nhật và monitoring. Không cài auto git pull/webhook/code deployment.

References cho operational configuration: [Nginx proxy buffering](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_buffering),
[Certbot renewal](https://eff-certbot.readthedocs.io/en/stable/using.html#renewing-certificates),
[uv deployment](https://docs.astral.sh/uv/guides/integration/fastapi/#deployment).
