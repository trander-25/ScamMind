# API refocus additions — ADR-0015 (2026-11-30)

Current boundary configuration: `DEMO_ENABLED=false` không đăng ký /v1/demo/* và không
import/khởi tạo Mock Partner module; Personal/partner REST + Core vẫn được đăng ký độc lập.
Default true cho website demo hiện tại. Không đổi `.env`; restart process để áp cấu hình.
Đây là source separation, chưa thực hiện runtime acceptance của chế độ tắt demo.
SSE draft nay lọc explicit payment guarantee/authorize/unblock bằng cùng regex reconciliation;
partner blocked có prefix giữ block. Guardrail heuristic, không bảo đảm ngữ nghĩa mọi câu.

Schema nguồn: `pipelines/scammind/schemas.py`, `entry.py`, `apps/api/mock_partner.py`.
Giữ messages/status/SSE/revision/idempotency/retention contracts bên dưới. Source implemented,
chưa runtime acceptance revision này. OpenAPI được FastAPI sinh khi app chạy, không snapshot mới.

Demo UI simplification 2026-11-30 không đổi schema/validation phía server. Personal gửi trực
tiếp, Simulator bỏ AI_CONSENT interstitial; cả hai gửi consent=true khi tạo phiên sau hành động
kiểm tra, partner_consent=false. Flag kỹ thuật không chứng minh informed consent và không cấp
quyền report/payment. Real partner vẫn phải quản lý consent trước /v1/partner/sessions. Optional
conversation/evidence sharing không tự bật. [UI review](../validation/MOBILE_DEMO_REFINEMENT.md).

| Method/path | Input / auth | Output / semantics |
| --- | --- | --- |
| POST /v1/partner/entry | EntryInput + X-Partner-Key backend-only | EntryResult, zero LLM/no AI session |
| POST /v1/partner/sessions | SessionInput + partner_context + X-Partner-Key, consent | Existing state/access_token; mode forced partner |
| GET /v1/demo/scenarios | Public | Synthetic fixture metadata, không AI truth |
| POST /v1/demo/entry | DemoEntryInput | entry, signed attempt_token, server partner_context, payment |
| POST /v1/demo/sessions | attempt_token, consent, partner_consent=false | Một phiên Core cho mỗi attempt đã yêu cầu AI |
| POST /v1/demo/payment-status | attempt_token | Chỉ đọc payment và outcome hiện tại, không tạo lượt AI |
| POST /v1/demo/payment-review | attempt_token, action; session_id và Bearer owner token nếu kết thúc hỗ trợ đã mở phiên | Mock Partner trả payment mới; `partner_review` hoặc `end_optional_assistance` |
| POST /v1/demo/payment-outcome | attempt_token, action; session_id và Bearer owner token nếu đã mở phiên | Mock outcome, attempt_reference, source, payment_owner, payment; có thể kèm outcome_status_url |

X-Partner-Key so sánh constant-time với PARTNER_API_KEY; rỗng =>503 integration not configured,
sai =>401. Không thay `.env` hoặc lộ key browser. Đây là integration boundary tối thiểu,
chưa per-tenant production auth. Partner source bị server ép authenticated_partner. Public
POST /v1/sessions từ chối partner_context hoặc mode partner (403), còn personal/legacy sandbox.
Không cho browser gửi flags để sửa signed demo context. Owner token bắt buộc với session resource.

EntryInput: transaction(default empty), partner_context(required), purpose_choice optional
daily/family/purchase/work/investment/other, screening_text<=2000, skip_screening=false,
user_requested_help=false, language=vi|en. EntryResult: status, requires_ai,
partner_payment_status, can_skip, question, reason, source=deterministic_entry_policy.
Statuses: NOT_REQUIRED/QUICK_SCREEN/SCREEN_COMPLETE/AI_INTERVENTION_REQUIRED/PARTNER_BLOCKED/
USER_REQUESTED_HELP. Không kết quả entry nào authorize payment hoặc chứng minh safety.

PartnerContext: source mock_partner|authenticated_partner, reference1..100 chars,
payment_status allowed|warning|blocked, mandatory_control none|verify_with_partner,
warning_message<=500, screening_requested=false. Độc lập transaction.recipient_status.
Block/mandatory xét trước purpose/skip. Hard block chỉ mở AI khi user xin giúp, vẫn blocked.

DemoEntryInput nhận scenario_id, attempt_token tùy chọn, amount là số nguyên VND dương,
purpose tối đa 2.000 ký tự và các screening fields nêu trên. Tổng amount cộng fee không vượt
balance từ fixture. Browser không được gửi risk/policy flags. HMAC token tham chiếu attempt trong
bộ nhớ một worker và hết hạn sau một giờ. V2 yêu cầu tạo attempt mới với token từ bản cũ.

`payment` giữ riêng `receiver_risk` (green/yellow/red/unknown), `transaction_risk`
(normal/suspicious/high_risk/unknown), `status` (allowed/review_required/temporarily_held/blocked),
`review_available`, `can_end_optional_assistance` và `confirmation_ready`.
Demo entry thêm PARTNER_REVIEW_REQUIRED và PARTNER_HELD. PartnerContext legacy vẫn dùng
`warning` để diễn đạt review hoặc hold với Core. Trạng thái lịch sử trong session lưu tín hiệu
tại thời điểm tạo phiên. Trạng thái hiện hành đọc từ `payment`.

`payment-review` dùng kết quả rà soát synthetic phía server. Chỉ attempt được yêu cầu rà soát
hoặc đang hold mới dùng được `partner_review`. `end_optional_assistance` đòi quyền allowed,
hỗ trợ tự nguyện, owner nếu có phiên và không có xử lý đang chạy hoặc khuyến nghị PAUSE_AND_VERIFY.
Một lần rà soát được ghi nhận. Gửi lại cùng action lấy trạng thái đã xác nhận.

`payment-outcome` nhận complete/pause/cancel/decline/end. Server kiểm attempt và owner khi
có phiên, rồi flush và đọc lại state. `complete` trả completed_in_demo hoặc failed_in_demo
khi đủ điều kiện. Trạng thái có cổng bảo vệ trả partner_blocked, partner_verification_required
hoặc paused_by_demo_partner_policy khi phù hợp. Hành động người dùng trả user_paused,
user_cancelled, user_declined_assistance hoặc assistance_ended. Terminal outcome được ghi một lần
trong attempt. Lặp lại action trả cùng outcome và attempt_reference. Entry/session lỗi 422,
status/review/outcome bị từ chối 409, owner không hợp lệ trả 404. Fast path không tạo session AI.
Outcome demo lưu mã trạng thái trong `State.outcome`. Kết quả thanh toán không được đưa vào
evidence hoặc tin nhắn ngữ cảnh. Simulator hiển thị biên nhận từ mã, kể cả khi mở phiên cũ
đã lưu JSON outcome.

State additions optional/default: input.partner_context; Intelligence.cognitive_context,
clarification_needed=false, clarification_reason; Decision.policy_version=2.0,
intervention_required=false, intervention_strategy; State.operational_metrics. Cognitive findings
dùng Finding evidence_id/exact excerpt và validation như facts/risk_signals. Không verified label.
Các strategy keys trong interventions.json; operational metrics là actual counts/duration khi
runtime chạy, không kết quả đã đo trong lượt refactor. Không SQL schema migration.

Public state giữ filter: Personal luôn bỏ intelligence; sandbox/partner chỉ trả intelligence
khi partner_consent. Processing/storage consent không tự cấp report-sharing consent.


# API v1

Hardening cập nhật theo ADR-0010. `Transaction.amount` là nullable khi chưa có thông tin.
State thêm processing và optional intelligence.context_coverage. Assistant messages thêm source.
GET `/v1/sessions/{id}/requests/{request_id}` yêu cầu owner token, trả running/not_found/complete,
với cached result đã lọc theo quyền khi complete. Endpoint không gọi inference.
HTTP 504 biểu thị vượt deadline 110 giây, caller kiểm tra request status với key cũ trước khi gửi
lượt mới. HTTP 503 cho storage unavailable. Cookie visitor được ký HMAC để giới hạn qua nhiều sessions.
Readiness kiểm tra SQL và DeepSeek model metadata, cache 60 giây; thiếu AI readiness trả 503.
Swagger CSP đã cho phép đúng CDN resources cần cho trang docs; app chính dùng CSP self.

Base origin mặc định http://127.0.0.1:8080. OpenAPI tại `/openapi.json`, Swagger `/docs`.

| Method | Path | Hành vi |
| --- | --- | --- |
| GET | /health/live | Process liveness |
| GET | /health/ready | Database schema reachable, key configured flag |
| POST | /v1/sessions | consent, mode, transaction, trigger; trả state và access_token một lần |
| GET | /v1/sessions/{id} | Load state thuộc owner |
| POST | /v1/sessions/{id}/messages | revision, request_id, text, external_conversation, end_session, decline, language |
| POST | /v1/sessions/{id}/evidence | Cùng contract text evidence, chưa upload file |
| GET | /v1/sessions/{id}/assessment | Decision, response, context level |
| GET | /v1/sessions/{id}/timeline | Actual agent task status và latency |
| POST | /v1/sessions/{id}/outcome | TurnInput.text là outcome; kết thúc phiên |
| DELETE | /v1/sessions/{id} | Xóa state và replay data, anonymize usage session reference |
| POST | /v1/analyze | One-shot TurnInput thêm consent=true, tạo session và trả access token |

Header `Authorization: Bearer <access_token>` áp dụng mọi endpoint của session. Frontend giữ quyền từng phiên
trong localStorage của hồ sơ trình duyệt. Reload đọc state từ API. Con trỏ phiên Personal nằm trong
sessionStorage, Simulator có con trỏ và metadata riêng trong localStorage.
Tạo Sandbox mở công khai trong development và production. Personal và Sandbox dùng chung
visitor/IP limits và ngân sách AI toàn máy chủ. Mỗi session có owner token riêng.
Personal responses bỏ intelligence report.
Partner-facing report chỉ hiển thị khi sandbox/partner và partner_consent.

Legacy report URL (không còn entry navigation) lưu tường trình qua `/outcome` với `text`, `revision` và `request_id`. Session GET đọc lại tường trình với owner token. [Frontend và lịch sử](../architecture/FRONTEND.md)

`TurnInput.language` là tùy chọn với giá trị `vi` hoặc `en`. Khi bỏ qua hay truyền `null`, hệ thống chọn `vi` và giữ tương thích với fingerprint của request cũ. Prompt và phản hồi policy theo ngôn ngữ được chọn. Evidence excerpts được bảo toàn.

GET `/`, `/protect`, `/sandbox` và `/developers` phục vụ cùng HTML native, hỗ trợ reload và deep links. Turn/SSE contracts giữ nguyên; entry/partner/demo additions theo ADR-0015 ở đầu tài liệu. [Frontend](../architecture/FRONTEND.md)

404 gồm session thiếu, hết hạn hoặc token sai. 409 khi revision/key conflict. 422 khi schema/consent
không hợp lệ. 429 cho rate limit. Provider/validation failure trả state và error=ai_unavailable với
HTTP 200 để caller nhận revision mới và dữ liệu được lưu. User có thể gửi lượt mới, replay key cũ
trả cùng failure. Timeout browser không tự retry paid call.

Ví dụ session body `{"consent":true,"transaction":{"amount":3000000}}`.
Ví dụ turn body `{"revision":0,"request_id":"client-request-001","text":"Tôi sắp chuyển tiền."}`.
Evidence/structured contracts được định nghĩa trong pipelines/scammind/schemas.py, OpenAPI sinh tự động.

## Interactive mode

Theo [ADR-0012](../decisions/0012-interactive-background-persistence.md), header tùy chọn
`Prefer: respond-async` áp dụng POST `/v1/sessions`, `/messages`, `/evidence` và `/outcome`.
Frontend gửi header này mặc định. Client bỏ header tiếp tục nhận 201 khi tạo và 200 sau khi
turn/final save hoàn tất. `/v1/analyze` giữ hành vi đồng bộ.

Tạo phiên trả 202 với `{state, access_token, persistence:"pending"}` khi đã cấp quyền trong
RAM cache, SQL create tiếp tục chạy. ID/token dùng được ngay trên cùng worker. Turn trả
202 với `{status:"running", request_id, status_url}` và Location là đường dẫn GET tương ứng.
Response có `Preference-Applied: respond-async`. Validation, rate limit và key conflict vẫn
có thể trả lỗi trước 202; 202 xác nhận đã tiếp nhận, chưa khẳng định inference/write thành công.

GET status có thể trả `{status:"running", result:null, persistence:"pending"}` hoặc
`{status:"complete", result:{state,...}, persistence:"pending"|"saved"|"failed"}`. Complete
cho biết có kết quả xử lý; saved mới xác nhận final write thành công. Kết quả durable sau cache
miss/restart dùng contract cũ complete/result và có thể không có trường persistence. Personal
report filtering và owner token áp dụng cả snapshot cache lẫn SQL.

Nếu SQL lỗi trước khi có kết quả, job trả complete với `error=storage_unavailable`; gián đoạn
khác có `error=request_interrupted`. Lỗi final save giữ kết quả AI và đánh dấu persistence failed,
có thể kèm `storage_error` chỉ chứa exception class. Client kiểm tra trạng thái thay vì tự gọi
lại model. Các lỗi job xảy ra sau 202 được đọc qua GET, không đổi mã HTTP của POST đã trả.

Lượt tiếp theo chờ lần ghi trước trong server task. DELETE chờ pending tasks trước khi xóa SQL.
Graceful shutdown drain các task. Cache chỉ hoạt động một native worker; crash trước commit có
thể mất dữ liệu pending. Atomic SQL claim/checkpoint/quota vẫn nằm trước paid inference.

## Streaming và context mở rộng

Theo [ADR-0013](../decisions/0013-joint-streaming-long-context.md), GET request status chấp nhận
`Accept: text/event-stream` với cùng Bearer owner token. Event `text` có `{text}` là snapshot
draft đã qua rule safety theo câu; event `done` chứa status/result/persistence theo quyền.
Heartbeat là SSE comment. Không đưa token vào URL. Không có Accept SSE thì GET JSON giữ nguyên.
Stream disconnect không hủy hoặc gọi lại inference. Client khôi phục bằng GET cùng request ID.
Draft có thể bị thay bằng lỗi nếu final schema/grounding không đạt, chưa là assessment cuối.

`TurnInput.text` và `external_conversation` tối đa 64.000 ký tự mỗi field. Body tối đa 524.288
bytes, toàn serialized LLM input tối đa 262.144 UTF-8 bytes. Không âm thầm truncate evidence.
Model window lớn hơn application cap; byte cap không là tokenizer.

`ORCHESTRATION_MODE=joint` mặc định sinh response/intelligence trong một call. State/Decision/
Defense public contract giữ nguyên, policy vẫn do code quyết định. `sequential` giữ hai calls.
Lỗi AI thêm `error_code` ổn định như context_limit, quota_exceeded, provider_timeout,
schema_validation hoặc incomplete_output. Timeline validation chỉ giữ path/type, không raw output.
Memory rate limits 60/visitor/session/min và 600/IP/min, tối đa 20.000 keys. Window reset khi
restart; chọn database backend để giữ counter qua restart. AI budget/concurrency luôn trong SQL.

## VPS/chat profile — ADR-0014

Defense/State.response thêm optional `suggested_questions` mặc định [], tối đa 3 strings, mỗi
string 1–160 ký tự. Đây là câu hỏi model gợi ý user hỏi tiếp, cùng inference với message; không
là câu trả lời giả của user. UI ưu tiên chúng và vẫn đọc quick_replies cũ. Message có thể chứa
newline, bullets và **emphasis**; render dùng DOM text nodes, không HTML từ model.

Decision.terminal là kết luận kiểm tra giao dịch. Nó không tự chuyển State.status thành completed;
user vẫn có thể gửi follow-up. End/decline/turn cap mới kết thúc session. Simulator dùng cả
decision.terminal và status. Outcome endpoint/legacy report URL giữ compatibility, entry UI đã bỏ.

Claim request/revision và input checkpoint commit atomic trước model. Owner-authenticated GET
nạp cache; cache eviction không xóa dữ liệu SQL hoặc quyền sở hữu. Giới hạn payload cache 64MiB,
96 sessions, 2 recent results, TTL 300s. Replay cũ vẫn đọc SQL. Đây không là distributed cache.

Mặc định 6 active turns, 12 waiting, đợi slot tối đa 15s. Admission full trả HTTP503
`{error:service_busy}` và Retry-After5 trước inference. Queue timeout sau 202 trả done với
error service_busy, error_code queue_busy và persistence not_started; chưa claim revision/call AI.
Client giữ input và cho user gửi lại có chủ đích. Không tự retry POST. Unknown transport errors
vẫn kiểm tra request_id trước khi resubmit.
