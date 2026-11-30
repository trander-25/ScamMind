# Boundary/consent update — ADR-0015

Partner controls được server gắn: authenticated partner endpoint hoặc HMAC demo receipt
domain-separated với visitor cookie. Public creation từ chối trusted partner context/mode partner.
Mock receipt v2 ký HMAC, chứa tham chiếu opaque tới attempt trong bộ nhớ một worker, hạn một giờ.
Server giữ context đã redaction và quyết định mock. Không đưa biến role hay câu chuyện mẫu vào token,
log hoặc URL. Terminal outcome của mỗi attempt được chốt một lần và trả lại khi lặp cùng action.
Ứng dụng đối tác vẫn sở hữu payment authorization và chống double-spend thật.
Partner key mặc định disabled; không browser storage. Chưa tenant isolation/key rotation/delegated
authorization, cần security acceptance trước real partner rollout.

Demo UX mới theo yêu cầu user đã bỏ checkbox/notice và AI_CONSENT screen. Khi user bắt đầu
kiểm tra, client gửi consent=true theo session contract; không coi flag này là bằng chứng
informed consent. Demo mới gửi partner_consent=false, không tự cấp report-sharing. Real partner
vẫn chịu trách nhiệm consent phù hợp trước session; backend validation/ownership/report filtering
giữ nguyên, report consent không là quyền thanh toán. Conversation/evidence sharing vẫn do user
lựa chọn. [Phạm vi source/static review](../validation/MOBILE_DEMO_REFINEMENT.md).
Existing response filter còn áp dụng cho mode partner. Fast-path không lưu transcript hoặc AI session. Signed
entry receipt tạm nằm ở browser; lịch sử phiên AI có receipt và owner token nhạy cảm như trước.
Partner status và receiver status độc lập. Outcome server kiểm owner + signed reference + durable
state; không tin nút browser hoặc câu trả lời model. Core không authorize/execute/unblock payment.
Các guardrails vẫn heuristic; source/static review chưa chứng minh runtime security hoặc privacy.


# Security và privacy

Hardening theo ADR-0010 đã thêm production config validation, TrustedHostMiddleware, signed visitor
cookie, actual-body byte limit, quota 429 và storage 503 normalization. Global concurrency và quota
scopes được bảo vệ trong SQL. Visitor limits bổ sung IP/session limits. Production factory chặn
custom provider/store, runtime dùng PostgreSQL verify-full và DeepSeek thật. app deadlines bảo vệ
request và paid calls; unknown outcomes giữ conservative usage reservation/lease.
Expiry purge thực hiện batch 100 mỗi phút. UI localStorage giữ quyền từng phiên và metadata,
sessionStorage giữ con trỏ phiên Personal. Transcript và evidence đọc lại từ API.
Native process chạy trên host; template service giới hạn filesystem và user. Public host/TLS và
backup/restore cần kiểm chứng riêng.

Ownership token random 256-bit, database chỉ giữ SHA256. Token chuyển Bearer header, không qua URL.
Session IDs khó đoán, mọi truy cập resource đều kiểm tra owner. Cùng origin frontend/API, mutation
kiểm tra Origin khi có. Không wildcard CORS. Tạo phiên Personal và Sandbox mở công khai.
Hai chế độ dùng chung rate limits theo visitor/IP và ngân sách AI toàn hệ thống. Mọi thao tác
trên dữ liệu phiên vẫn yêu cầu owner token. Ai dùng chung hồ sơ trình duyệt có thể mở lịch sử.

Redaction chạy trước persist/LLM cho labelled OTP/PIN/password, email, API key, database URL và
chuỗi số dài. Đây là heuristic, chưa bao phủ mọi dạng PII hoặc secret. Không yêu cầu dữ liệu nhạy cảm.
Không log request body, prompt, upstream error body hoặc private model reasoning. Agent timeline chỉ
có task/status/model/latency và exception type. Structured hypotheses không là independent verification.

Evidence injection được coi untrusted data trong system prompt. Exact ID/excerpt validator chặn
fabricated references. Output filter chặn URL/số dài/key và mẫu yêu cầu credential. Đây là guardrails
ban đầu, chưa được red-team rộng. Không có tự truy cập URL/QR, tool call hoặc payment enforcement.

Actual request body giới hạn 512KiB kể cả chunked, text limits qua Pydantic. Screenshot upload chưa implement. Consent được yêu cầu khi tạo session. Không sử dụng conversation
cho training. Partner intelligence chỉ trả trong sandbox/partner có partner_consent. Delete API xóa state/replay.
Expiry logical mặc định 7 ngày, physical cleanup theo batch mỗi phút. Database encryption at rest
thuộc cấu hình cloud provider, chưa xác minh từ app. HTTPS termination cần hosting reverse proxy.

Theo ADR-0013, rate_limit_backend=memory chỉ áp dụng một worker, atomic trong event loop,
capacity 20.000 keys và reset frequency khi restart. AI budgets/reservations/global concurrency
vẫn atomic SQL. Database rate backend giữ lựa chọn persistent frequency counters. Streaming draft
được kiểm tra theo câu và có thể bị từ chối khi final validation fail; chưa là final assessment.
Adapter metadata dư có audit và không tự sửa facts/enum. Redaction email đã giới hạn độ dài regex
và bỏ qua scan khi không có @ để tránh độ trễ với chuỗi dài không có khoảng trắng.

## ADR-0014 updates

Cache giữ quyền owner/retention và payload target64MiB, 96 sessions, hai recent replay results.
Admission 6 active/12 waiting/15s, queue full trả busy và không gọi model. Prompt/schema cache
chỉ chứa static content, không chia sẻ verdict giữa users. Claim+checkpoint commit atomic.
Safety checks từng field, giữ scope phủ định trong ngoặc/past disclosure; OTP/PIN dùng word
boundary. Optional unsupported hypotheses bị quarantine/audit; core grounding không bị bỏ qua.
Unique case-only quote match được đổi về source span thật, không semantic/fuzzy repair. Model
HTML không được render, emphasis/bullets dùng text nodes. Không log raw private user/model data.

UI static assets (/assets/* thành công/304) được public revalidation bằng ETag, max-age=0;
không chứa session data. HTML/API/SSE/errors giữ no-store. Đây là ngoại lệ cache chỉ cho asset
trong refactor UI 30/11, không thay ownership hoặc authentication.
