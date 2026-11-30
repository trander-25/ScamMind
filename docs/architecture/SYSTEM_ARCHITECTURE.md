# Kiến trúc product hiện tại

Current boundary configuration: `DEMO_ENABLED=false` không đăng ký /v1/demo/* và không
import/khởi tạo Mock Partner module; Personal/partner REST + Core vẫn được đăng ký độc lập.
Default true cho website demo hiện tại. Không đổi `.env`; restart process để áp cấu hình.
Đây là source separation, chưa thực hiện runtime acceptance của chế độ tắt demo.
SSE draft nay lọc explicit payment guarantee/authorize/unblock bằng cùng regex reconciliation;
partner blocked có prefix giữ block. Guardrail heuristic, không bảo đảm ngữ nghĩa mọi câu.

2026-11-30. Source of truth cho refocus: [ADR-0015](../decisions/0015-cognitive-defense-partner-boundary.md).
Code đã thay đổi; chưa chạy API/SQL/DeepSeek hoặc test suite trên revision này.

## Context-Adaptive Cognitive Defense Engine

ScamMind là B2B2C: ngân hàng/ví tích hợp engine qua REST; người dùng trải nghiệm trong app đối tác.
Sandbox chứng minh tích hợp bằng dữ liệu synthetic. USP là adaptive cognitive defense: giúp người
dùng nhận ra thao túng, xem lại căn cứ tin và tự kiểm chứng, không thay quyết định của ngân hàng.

| Ranh giới | Sở hữu | Không sở hữu |
| --- | --- | --- |
| Mock Partner / Phone | Synthetic accounts, balance, recipient/risk/policy inputs, demo outcome | Banking infrastructure thật, AI Engine riêng |
| Integration API | Context input, defense sessions, guidance/intelligence output, ownership guards | Payment execution/authorization |
| ScamMind Core | Context, Fast Path, JointTurn, Intelligence/Defense roles, grounding, policy, safety, session persistence | Balance, blacklist, fraud detector, payment processing |
| External partner | Accounts, recipient intelligence, monitoring/scoring, fraud detection, authorization, mandatory controls và final payment decision | Không chuyển các trách nhiệm này sang Core |

Core không import apps hoặc research implementations. Không paper-to-paper dependency. Native process,
FastAPI + vanilla web + SQLAlchemy/psycopg PostgreSQL + existing DeepSeek HTTPX provider giữ nguyên.

```mermaid
flowchart TD
    Personal[Personal Protection / user asks] --> Sessions[Shared session and turn API]
    Mock[Mock Partner / signed synthetic context] --> Entry[Entry policy / no LLM]
    Partner[Authenticated external partner backend] --> Entry
    Entry --> Fast[NOT_REQUIRED / QUICK_SCREEN / SCREEN_COMPLETE]
    Entry -->|intervention needed / consent| Sessions
    Sessions --> Claim[SQL create / claim / input checkpoint]
    Claim --> Joint[Default one JointTurn inference]
    Joint --> Gateway[Provider / atomic SQL budget]
    Gateway --> AI[DeepSeek real inference when invoked]
    AI --> Draft[Sentence safety / owner-scoped SSE draft]
    AI --> Validation[Schema / exact evidence grounding]
    Validation --> Policy[Deterministic advisory policy v2]
    Policy --> Final[Response reconciliation / final safety / SSE done]
    Final --> Save[Background SQL state and replay save]
    Final --> Client[User guidance / optional report]
    Client --> Payment[Partner owns payment decision]
```

## Context và intervention

Entry policy không gọi provider hoặc tạo session. Với default memory rate limiter, entry request
không có SQL work; startup/readiness và optional database rate backend vẫn có SQL dependency.
Hard block/control trước skip/purpose choice. Optional routine choice kết thúc screen, không là
whitelist safety. Có free text/purpose thì cần adaptive assessment thay vì keyword safety verdict.

Sau consent, mỗi user turn dùng chung Engine; không background interview hoặc inference loop.
Intelligence/Defense là hai logical roles trong một JointTurn mặc định; sequential hai calls còn
là cấu hình đối chiếu. Không thêm call intent classifier/safety judge/strategy selector.

LIMITED/PARTIAL/FULL là heuristic completeness của evidence về purpose/request/requester/circumstances,
không là risk level hoặc mục tiêu phải đạt. FULL cần grounded coverage, không đếm lượt. Chỉ
ASK_CONTEXT khi có clarification_needed + reason + missing_information. Transfer request, amount,
new recipient, missing context/decline không tự nâng risk. Credential request hoặc urgent+financial
cues => PAUSE_AND_VERIFY; grounded meaningful cues => RECOMMEND_VERIFICATION. Partner controls
được giữ nhưng không tự gán high cognitive risk. Không cần hỏi thêm => NO_ADDITIONAL_WARNING,
không xác nhận an toàn. Stop/decline/turn cap kết thúc hỏi, không hủy partner control.

CognitiveContext gồm stated purpose/relationship/trust/benefit/pressure/threat/secrecy/verification,
mỗi finding trỏ exact excerpt/evidence ID. Unknown bỏ trống; unresolved assumptions giữ bất định.
Không suy đoán personality, bệnh lý hoặc dễ bị lừa. Quotes chưa là verified facts.

Intervention library EXTENSION gồm 10 guidance strategies; policy lựa chọn context acquisition,
pause, verification, abstention hoặc escalation. Reconciliation bổ sung grounded trust reflection/
alternative framing khi có căn cứ, kiểm câu authorize/guarantee và giữ block. Các strategy khác
là prompt guidance, chưa có selector/đánh giá độc lập. Regex/prompt không phải semantic proof.

## Contracts, storage và payment boundary

PartnerContext server-owned độc lập recipient_status; mode partner chỉ qua authenticated endpoint.
Demo policy đến signed fixture receipt, không browser flags. Outcome guard thuộc Mock Partner,
không Core. Đối tác thật tự authorizes/executes; Core chỉ advisory, không gỡ block hoặc quản lý ví.
Consent processing/storage và partner report sharing tách riêng. Public response bỏ intelligence
trong Personal hoặc khi chưa partner_consent. Owner token vẫn bảo vệ mọi session resource.

SQL schema v1 không đổi: state JSON thêm partner_context/cognitive_context/strategy/operational_metrics.
Messages, evidence, decision, response, timeline, outcome, request replay và usage vẫn thật khi runtime
hoạt động. Không financial tables. Fast-path demo không giữ transcript/session/outcome trong DB.
Retention/deletion/redaction như security docs; processing và final persistence là hai trạng thái khác.

## Latency, resource và reliability boundary

Giữ ADR-0012/0013/0014: session 202 ID/token trước final create save, bounded RAM cache 96 sessions /
target64MiB TTL300s, one worker, queue6 active/12 waiting/15s, SQL pool3+2. Paid inference vẫn đợi
durable claim/checkpoint/budget reservation, không bỏ guard để tăng UX. Final result publish trước
final save; client theo persistence, graceful shutdown drain. Forced kill có thể mất pending data.

Streaming message-first JSON, sentence filter, final schema/grounding/safety; draft có thể bị rút
khi final fail, không dùng để bật payment controls. Không tự retry paid streaming. Idempotent
request ID + revision arbitration + persisted replay ngăn call lặp; retry user có chủ đích.

Text/external_conversation tối đa64k ký tự mỗi field, serialized model input256KiB, body512KiB,
không âm thầm cắt evidence. Recent3 assistant messages và previous_assessment giữ context, không
biến nhận định trước thành evidence. System prompt cache process-local, không cache kết luận cross-user.

Giữ model/key/DSN/rate/budget hiện hữu: DeepSeek flash, joint2048 output tokens, thinking disabled;
35s provider/85s turn/110s HTTP deadlines. Memory limits60 visitor/session và600 IP mutations/min,
budget/concurrency SQL atomic. Không benchmark hoặc tuning số mới trong đợt này.

VPS mục tiêu2vCPU/3GB/30GB/200Mbps ở VN/SG, DB US East có latency liên vùng. Chưa có host deploy;
native startup từng SQL timeout. Revision này không chứng nhận production readiness; cần controlled
runtime acceptance, provider quality và partner tenant/auth review trước rollout.
