# Kiến trúc product hiện tại

## Hardening cập nhật ngày 2026-11-29

ADR-0010 bổ sung checkpoint input, State.processing, recovery lease 120 giây, guarded save và
owner-scoped request status. Quota scopes/reservation được cập nhật atomic trong SQL transaction,
global concurrency dùng row lock/usage lease, unknown usage giữ conservative reservation.
App có deadline HTTP 110s, AI turn 85s, inference 35s, DB/pool 5s. Không tự retry paid requests từ UI.
Visitor cookie được ký HMAC, kết hợp IP/session limits. Body cap áp dụng actual bytes, kể cả chunked.
Readiness offload DB và dùng DeepSeek metadata probe cache 60s. Retention purge batch 100 mỗi phút.
Production factory yêu cầu real PostgreSQL/TLS/AI credentials và chặn custom provider/store injection.

Context coverage optional có bốn nhóm với exact source spans, code tính completeness. State cũ
không có coverage vẫn được load theo fields đã lưu. Policy version 1.1. amount chưa cung cấp là null.
Thông báo assistant có source llm hoặc decision_policy. UI giữ owner token/pending ID từng phiên
trong localStorage, khôi phục sau reload và không tự điền transaction amount cho Personal.

Kiến trúc hardening và verification xem ADR-0010 và production readiness review.
Native deployment là hướng vận hành.

```mermaid
flowchart TD
    Web[Personal / Sandbox] --> API[FastAPI / ownership / memory rate limit]
    API --> Checkpoint[SQL create / claim / input checkpoint]
    Checkpoint --> Mode{orchestration_mode}
    Mode -->|joint default| Joint[One JointTurn inference]
    Mode -->|sequential| Seq[Intelligence then Defense]
    Joint --> Gateway[DeepSeekGateway / atomic SQL budget]
    Seq --> Gateway
    Gateway --> DeepSeek[DeepSeek real API / thinking disabled]
    DeepSeek --> Draft[Message prefix / sentence safety]
    Draft --> SSE[Owner-scoped SSE text]
    SSE --> Web
    DeepSeek --> Structured[JSON schema / audited extra metadata adapter]
    Structured --> Grounding[Exact excerpts and evidence IDs]
    Grounding --> Policy[Deterministic policy / final safety]
    Policy --> Result[Final result / SSE done]
    Result --> Web
    Result --> SQL[Background state and replay save]
    Gateway --> Usage[Background settlement / tracked shutdown]
```

Store.claim so sánh revision bằng atomic update trước paid calls. Chỉ một request có thể chiếm
revision. Request key và fingerprint bảo vệ replay. Completed replay trả snapshot cũ, không gọi
model. Crash giữ checkpoint và request running. Khi owner load sau lease, recovery hoàn tất request
với lỗi interruption đã lưu. Caller có thể gửi lượt mới có chủ đích, không tự retry paid inference.

State JSON bao gồm input, evidence, messages, questions, intelligence, decision, response và timeline.
Evidence lưu source type/reference, exact content đã redacted, verification unverified. Không có
automatic independent verification. Product không gọi payment API. Mandatory warning giữ high
risk pause ngay cả khi model không tìm thấy signal bổ sung.

Context LIMITED khi chưa biết purpose và không có external conversation, PARTIAL khi đã có một
phần nội dung, FULL khi có đủ purpose/request/requester/circumstances với grounded excerpts.
State cũ thiếu context_coverage dùng purpose_known/sufficient_context. Đây là project heuristic
dựa trên structured extraction, chưa là coverage classifier được đánh giá độc lập.

Stop khi user end/decline hoặc đạt giới hạn turns; policy terminal là advisory và chat vẫn mở.
Mỗi lần gửi tạo một
tracked task; không có vòng lặp inference tự chạy. Joint mode mặc định dùng một call; sequential
là phương án đối chiếu hai calls. Streaming không tự retry paid call sau khi mở stream. Budget
reserve trước từng attempt. LLM_MAX_INPUT_BYTES=262144 giới hạn serialized input theo UTF-8 bytes.
Giữ đủ evidence ID/type/content và ba assistant messages gần nhất; không nhân đôi user history.
Vượt bound trả context_limit, không âm thầm cắt evidence. Text/external_conversation nhận tối đa
64.000 ký tự mỗi field, body tối đa 512KiB. Summaries/retrieval nâng cao còn planned.

Rate limit một worker mặc định ở RAM, 60 mutations/visitor/session/phút và 600/IP/phút;
RATE_LIMIT_BACKEND=database giữ phương án SQL. AI money/concurrency budget luôn ở SQL. Production
startup warm ba connections. Final save và usage settlement chạy nền, drain khi shutdown.
[ADR-0013](../decisions/0013-joint-streaming-long-context.md) ghi boundary và giới hạn.

## Interactive tasks và deferred final save

Frontend chọn `Prefer: respond-async`. InteractiveSessions giữ owner-scoped cache và trả 202
để client nhận phiên/trạng thái trước khi SQL write hoàn tất. Engine callback publish kết quả
trước final save; GET status trả result và persistence pending/saved/failed. Input checkpoint,
claim và ngân sách vẫn được xác nhận trước inference. Lượt sau chờ save của lượt trước để giữ
thứ tự. Deletion và graceful shutdown drain tracked tasks.

Cache có giới hạn 96 session, TTL mặc định 300 giây, kiểm tra retention deadline. Chỉ dùng một
native worker. Forced kill có thể làm mất dữ liệu chưa commit; SQL recovery vẫn dùng checkpoint
và lease. Không có durable task queue hoặc multi-worker coordination. [ADR-0012](../decisions/0012-interactive-background-persistence.md)

## VPS/cache profile — ADR-0014

Claim revision/request và input checkpoint hiện atomic trong cùng transaction; checkpoint()
riêng chỉ giữ compatibility. Final save không lặp update replay. Global reserve mutex được giữ
trước statement đọc active count để có fresh snapshot; session check/count được gộp an toàn.
System prompt/schema cache là immutable, không chứa session data; user verdict không cache chung.
Joint input ở lượt sau kèm previous_assessment cùng phiên, cần đối chiếu lại evidence/corrections;
memory không là nguồn xác minh độc lập và không chia sẻ giữa sessions.
Owner GET backfill session cache, TTL/ownership/retention giữ nguyên. RAM giữ hai recent results,
replay cũ đọc SQL. Serialized payload target 64MiB/96 sessions; pending output được bảo toàn.

Admission tối đa 6 active/12 waiting, slot timeout 15s; release AI slot khi có result để final save
chạy song song. SQL pool 3+2, provider semaphore 6, one Uvicorn worker. Quarantine optional invalid
hypotheses và canonicalize unique case-only source spans có audit; core grounding vẫn strict.
Policy terminal là advisory completion, end/decline/turn cap mới đóng session. Xem
[ADR-0014](../decisions/0014-vps-cache-and-chat-experience.md) và
[VPS evaluation](../validation/VPS_DEMO_REVIEW.md). Chưa có distributed cache/job queue.
