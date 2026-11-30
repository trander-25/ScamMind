Landing visual follow-up: ba hàng Ngoài ứng dụng/Trong ứng dụng/ScamMind cùng mép chữ.
Phần Bổ sung một lớp phòng vệ cho con người dùng nền trắng/hồng chuyển nhẹ, panel partner
trắng và ScamMind blush, dấu cộng nối, mỗi bên ba ý; mobile xếp dọc. Nền drift nhẹ, connector
pulse và glint/icon hover theo ambient lifecycle/reduced-motion. Section/Experience spacing
được nới, các cards Experience dùng tông trắng/hồng thay hai mảng tối/sáng sát nhau. Giữ nội dung trách nhiệm và API/Core hiện có.
Build local đã cập nhật; chưa push/deploy.

Demo clarity bổ sung: một selector tình huống, tên plain VI/EN; “Đối tác đã chặn” đổi thành
“Ví đã chặn giao dịch”. Help giải thích đối tác=ngân hàng/ví, ý nghĩa chặn và thông tin AI nhận;
hover/click/keyboard/touch. Wallet facts chia từng dòng. Home bỏ final-invitation trùng.

# Current local UI source — 2026-11-30

Revision mới trên develop, chưa commit/push/deploy; live vẫn main 7eaa876. Personal gửi ngay,
không consent checkbox/notice. Simulator bỏ AI_CONSENT screen và đi trực tiếp sang xử lý nếu
entry cần AI sau hành động kiểm tra. Client gửi consent=true, partner_consent=false theo API
hiện hữu; không coi technical flag là informed consent. Real partner vẫn quản lý consent theo
contract. Conversation/evidence sharing, owner/delete, entry/payment guards và Core giữ nguyên.

Chat/Simulator vừa visual viewport, nội dung dài cuộn trong panel. Header compact trên tablet/
mobile, một hàng khi visible height thấp; mobile phone toàn chiều rộng, Situation dialog giữ
cùng sidebar. Integration ưu tiên B2B2C/partner ownership/ba bước kết nối; technical reference
đóng mặc định. Footer tổ chức brand/Experience/Partners và chỉ hiện trên trang đọc.
Build/ESLint và 11 kích thước browser static fixtures, không live API/SQL/AI mới. Chi tiết:
[MOBILE_DEMO_REFINEMENT](docs/validation/MOBILE_DEMO_REFINEMENT.md). Deployment report bên
dưới là bằng chứng lịch sử cho version live, không xác minh revision UI mới này.

# Current public deployment — context update 2026-11-30

Live https://scammind.pacevant.live, VPS103.77.243.59, native one-worker systemd/user scammind +
Nginx/Let's Encrypt, source main /opt/scammind. Production runtime env /etc/scammind/runtime.env,
SSH credentials ignored local/deploy/.env.vps, local product .env được phép thao tác nhưng không
commit/in secrets. Bootstrap DSN/SSH password không nằm trong service env. Partner backend-only
key đã cấu hình riêng; DeepSeek/model/DB/session secret/budgets giữ nguyên. Không Docker.

Readiness database/AI ready; SQL TLS/runtime role ít quyền đã kiểm.4 attempts DeepSeek mới,
28 HTTP +8 browser checks đạt: zero-AI entry/simulator, consent, partner auth/immutable block,
receipt tampering, replay, SSE, saved state, Enter, reload history, UI deletion. Ba samples
risk/benign/limited-context, không benchmark/accuracy claim; một collector browser lỗi đã ghi
trong report, usage không reset. Chỉ xóa synthetic diagnostic sessions, user sessions khác giữ nguyên.
PaceVant cũ stop/disable, domain cũ410; code/config/data còn để restore khi user yêu cầu.

**Rule lâu dài:** user yêu cầu push → commit/push develop, merge/push main. Main là deploy branch.
Không auto git pull/restart trên VPS khi push. Chỉ deploy/redeploy khi user yêu cầu rõ ràng.
Certbot renewal/systemd restart-on-failure không cập nhật code. Không tự chạy benchmark/load/human study.

Authority mới: docs/validation/VPS_DEPLOYMENT_2026-11-30.md,
docs/deployment/NATIVE_DEPLOYMENT.md, docs/deployment/GIT_RELEASE_WORKFLOW.md và AGENTS.md.
Các câu “runtime chưa chạy/host chưa deploy/no push/deploy” bên dưới ghi trạng thái **trước**
authorization deployment; dùng actual report mới cho những runtime cases đã xác minh, không
suy chúng thành toàn bộ quality/security/production certification. Multi-tenant auth và study vẫn pending.


# ScamMind — AI Context hiện tại

Current boundary configuration: `DEMO_ENABLED=false` không đăng ký /v1/demo/* và không
import/khởi tạo Mock Partner module; Personal/partner REST + Core vẫn được đăng ký độc lập.
Default true cho website demo hiện tại. Không đổi `.env`; restart process để áp cấu hình.
Đây là source separation, chưa thực hiện runtime acceptance của chế độ tắt demo.
SSE draft nay lọc explicit payment guarantee/authorize/unblock bằng cùng regex reconciliation;
partner blocked có prefix giữ block. Guardrail heuristic, không bảo đảm ngữ nghĩa mọi câu.

Snapshot source ngày 2026-11-30 trên develop, sau Product Refocus + strict B2B2C addendum.
Tài liệu để AI khác hiểu/sửa dự án. Đọc AGENTS.md và docs/INDEX.md trước thay đổi.
**Source implemented; runtime acceptance revision này chưa chạy.** Không claim production-ready,
model efficacy hoặc reproduction từ build/screenshots. Không secrets trong tài liệu này.

## 1. Sản phẩm và phạm vi

ScamMind là **Context-Adaptive Cognitive Defense Engine**, B2B2C. Ngân hàng/ví/nền tảng tích hợp
REST API; end users trải nghiệm trong ứng dụng của đối tác. USP adaptive cognitive defense:
nhận diện thao túng, xem lại căn cứ tin và tự kiểm chứng quyết định tài chính. Integration là
kênh phân phối, không USP. Không sản phẩm ví/fraud detector/blacklist hoặc chatbot ngân hàng chung.

Partner owns payment infrastructure. ScamMind owns cognitive defense workflow. Sandbox minh họa
tích hợp, không xây lại partner system. Technical-valid payment có thể xuất phát từ quyết định
bị thao túng ngoài app; Core bổ sung giải thích/hướng dẫn cho con người, không xác nhận scam certainty.

## 2. Ba ranh giới

| Layer | Files / trách nhiệm | Dữ liệu và ownership |
| --- | --- | --- |
| Mock Partner + Phone | apps/api/mock_partner.py, mock_partner_scenarios.json; apps/web/simulator.js | Demo-only accounts/balance/recipient/risk/policies/outcomes synthetic; không financial DB |
| Integration API | apps/api/main.py, interactive.py, security.py | Nhận transaction/partner/user context, session/ownership/revision/SSE, structured guidance/report |
| Core | pipelines/scammind/entry.py, engine.py, policy.py, interventions.py, schemas.py, gateway.py, storage.py | Context/Fast Path/JointTurn/evidence/safety/advisory policy/provider/SQL persistence thực |
| External partner | Ngoài repository | Accounts, recipient intelligence, monitoring/scoring/fraud detection, authorization, mandatory control, final payment execution |

Core không import apps/research implementation. Không direct dependency paper-to-paper. Thay Mock
Partner bằng real backend không viết lại Core. Không microservices/vector/RAG/bank tables mới.

```mermaid
flowchart LR
    Mock[Demo Mock Partner] --> API[Integration API]
    Real[Real partner backend] --> API
    User[Personal Protection user] --> API
    API --> Entry[Zero-LLM entry policy]
    Entry -->|needed and consented| Core[Shared ScamMind Core / JointTurn]
    Core --> LLM[DeepSeek provider]
    Core --> DB[Existing SQL sessions and usage]
    Core --> Response[Grounded cognitive intervention]
    Response --> UI[User / partner UI]
    UI --> Partner[Partner-owned payment decision]
```

## 3. Website: bốn tab

### Trang chủ `/`

Hero “Bảo vệ quyết định, không chỉ giao dịch.”, mô tả nhận ra thao túng/xem lại căn cứ tin/tự
kiểm chứng. Primary CTA mô phỏng, secondary kiểm tra tình huống. Các phần tiếp: APP manipulation
ngoài ứng dụng → partner và Core contribution → Limited/Partial/Full Context → loop5 bước
Understand/Recognize/Reflect/Verify/Reassess if useful → hai experiences → CTA cuối.
Không liệt kê paper hoặc score giả. Context completeness không là mục tiêu ép user hoàn thành.

### Kiểm tra an toàn `/protect` (Personal Protection)

User chủ động kể/paste text, kiểm tình huống/hội thoại/áp lực/verification rồi gửi trực tiếp,
không checkbox/notice consent trong demo, không report sharing mặc định. One composer: Enter gửi,
Shift+Enter xuống dòng, IME không gửi sớm. Bốn starter chips chỉ điền draft, không tự gọi AI.
Desktop: history trái, chat giữa, assessment hiện sẵn bên phải. <=68rem assessment qua dialog;
mobile dùng history drawer và analysis dialog mở khi cần. Assessment chia nhóm rõ, evidence hiện trực tiếp thay
vì details xổ xuống. Nhãn nguồn được dịch, không lộ enum kỹ thuật.
Warnings/actions chính nằm trong message; không phải đọc assessment để hiểu. Follow-ups từ response
thực, không hardcode mọi lượt. Intent redirect bằng prompt cùng call, không classifier call riêng.
Blacklist lookup/customer service/dispute/report/recovery không là module sản phẩm; đã gửi tiền
thì hướng dẫn khẩn cấp cơ bản liên hệ payment partner qua kênh độc lập, không hứa thu hồi.

### Mô phỏng giao dịch `/sandbox`

Phone là client API cùng Core. Desktop ví trái và một radio grid hai cột bên phải, mô tả ngắn
và tín hiệu ví ở dưới. Mobile mở cùng bộ chọn qua dialog. Nút chính ghim đáy ví, nội dung dài
cuộn trong screen. Nhãn xanh/vàng/đỏ từ receiver_risk. Transaction Risk và Partner Payment
Status có giá trị riêng từ Mock Partner. Câu hỏi AI hiển thị tối đa
ba quick_replies từ API và ô tự viết.

Screen flow: người nhận từ tình huống + amount/note → receipt → server entry → optional
quick screen hoặc partner warning → xử lý trực tiếp khi entry cần AI → adaptive conversation/optional
text evidence → grounded explanation/guidance → user choice → server-confirmed **mock** outcome.
Có thể follow-up/new context ở phiên active sau final advisory. Không mandatory video/scam category.

12 fixtures: cold, routine_screen, blocked, partial, full, risk, legitimate, insufficient, custom, held, yellow, failed.
Scenario role/name không gửi LLM. Quick replies điền ô để user xác nhận, conversation chỉ gửi
sau user chọn share; không hidden story/ground truth đi trước. Synthetic balance/recipient/policies
không database tài chính. Không hardcode AI output theo scenario.

### Tích hợp `/developers`

Trang ưu tiên mô hình B2B2C (đối tác → ScamMind → người dùng), ownership và ba bước kết nối.
API reference đóng mặc định trong details. Minh họa thay Mock Adapter bằng backend đối tác:
context/controls → authenticated entry API →
consented session → common messages/SSE → structured advisory → partner-owned payment decision.
cURL chỉ placeholders, key backend-only. Xem OpenAPI/Swagger khi backend hoạt động. Endpoint
partner disabled nếu chưa PARTNER_API_KEY. Shared key chưa thay multi-tenant/delegated production auth.

## 4. Fast Path và intervention necessity

`resolve_entry` zero LLM, không tạo AI session. Default memory limiter nên entry không làm SQL
request work; app startup/readiness hoặc optional database rate limiter vẫn có SQL dependency.

| Entry status | Semantics |
| --- | --- |
| NOT_REQUIRED | Normal không cần check, không AI/session |
| QUICK_SCREEN | Một câu hỏi optional, không AI |
| SCREEN_COMPLETE | Routine choice (chưa free text/purpose) hoặc skip optional, không safety verdict |
| AI_INTERVENTION_REQUIRED | Context cần assessment hoặc partner warning/mandatory; demo gửi technical consent flag khi tạo phiên |
| USER_REQUESTED_HELP | User chủ động xin hỗ trợ; demo gửi technical consent flag khi tạo phiên |
| PARTNER_BLOCKED | Block giữ nguyên, AI chỉ khi user xin giải thích |

Block/mandatory được xét trước routine choices/skip. Không whitelist bằng keyword. Ordinary
payment, amount, new recipient, transfer_request, missing context hoặc decline riêng lẻ không
đủ nâng risk. Free text/purpose không bị deterministically gắn nhãn safe hoặc scam.

Core policy v2: credential_request hoặc urgent+financial grounded cues => PAUSE_AND_VERIFY;
meaningful grounded cues => RECOMMEND_VERIFICATION; partner controls được giữ nhưng không tự
gán high cognitive risk. Chỉ ASK_CONTEXT với material gap + reason + missing information.
Không cần hỏi thêm => NO_ADDITIONAL_WARNING, không xác nhận an toàn. Stop/decline/cap kết thúc
interview; advisory terminal không tự đóng chat, user vẫn có thể hỏi tiếp khi state active.

`recipient_status` unknown/known/reported độc lập `payment_status` allowed/warning/blocked.
ScamMind không authorize/execute/unblock. Mandatory control none/verify_with_partner thuộc đối
tác; AI phản hồi khác cũng không bypass. Mock outcome guard ở server, không tin browser flags.

## 5. AI, context và safety

Default một structured JointTurn inference trả Defense + Intelligence; hai logical roles,
không hai model calls mặc định. Sequential còn là cấu hình đối chiếu. Không strategy-selector,
intent-classifier hoặc fake-judge inference riêng. Existing DeepSeek provider thực khi invoked.

Evidence: evidence_id/source_type/source_reference/content redacted/verification=unverified.
Finding exact excerpt phải tồn tại trong evidence ID. CognitiveContext optional chứa stated
payment_purpose/requester_relationship/trust_basis/expected_benefit/time_pressure/threat/
secrecy_request/verification_status và unresolved_assumptions. Không mental/personality diagnosis;
trích dẫn không chứng minh lời kể đúng. Prompts yêu cầu tối đa3 cognitive findings ngắn.

Context heuristic LIMITED/PARTIAL/FULL dựa structured grounded coverage purpose/request/requester/
circumstances, không đếm turns. Previous assessment là structured memory cần đối chiếu corrections,
không evidence mới. Không tự ép Full Context hoặc suy missing=fraud.

Interventions library10 strategies: context_acquisition, evidence_explanation, active_reflection,
consider_the_opposite, perspective_taking, cognitive_pause, independent_verification,
actionable_defense, abstention, human_escalation. Policy có selector cho nhóm chính; các strategy
khác prompt-guided. Reconciliation thêm trust reflection/alternative framing khi có căn cứ,
lọc explicit authorize/guarantee, bảo toàn block/pause, clear question_key khi không cần hỏi.
Guardrails heuristic, không semantic proof. Message concise, optional structured checklist.

Draft SSE chỉ publish completed safe sentences, chưa final. Final schema/grounding/safety và
policy/reconciliation quyết định final message. Draft không kích hoạt nút payment. Validation
failure giữ error/revision, không giả lập thành công hoặc tự sửa evidence/model verdict.

## 6. REST contracts

| Endpoint | Purpose / auth |
| --- | --- |
| POST /v1/sessions | Personal/legacy advisory sandbox; consent, không trusted partner_context |
| POST /v1/partner/entry | EntryInput -> EntryResult, backend X-Partner-Key |
| POST /v1/partner/sessions | Consented trusted context, mode forced partner, backend key |
| GET /v1/demo/scenarios | Public synthetic metadata, no AI |
| POST /v1/demo/entry | Scenario/user input -> entry + signed attempt_token + partner_context + payment |
| POST /v1/demo/sessions | Signed receipt + consent -> common session/token |
| POST /v1/demo/payment-status | Đọc lại trạng thái và kết quả của attempt |
| POST /v1/demo/payment-review | Mock Partner rà soát hoặc kết thúc hỗ trợ tự nguyện |
| POST /v1/demo/payment-outcome | Signed receipt/action + optional owned session -> guarded mock outcome |
| GET /v1/sessions/{id} | Owner-scoped state |
| POST /v1/sessions/{id}/messages or /evidence | revision/request_id/text/external_conversation/decline/end_session/language |
| GET /v1/sessions/{id}/requests/{request_id} | Status/SSE; owner token, readonly recovery |
| GET /v1/sessions/{id}/assessment or /timeline | Existing readonly session views |
| POST /v1/sessions/{id}/outcome | User-reported note, không payment authorization |
| DELETE /v1/sessions/{id} | Owner deletion |
| POST /v1/analyze | Existing one-shot, consent required |

Session access_token cấp một lần; Bearer header, không URL. 202/respond-async tạo ID/token trước
SQL final save, persistence=pending khác saved. Turn task trả status_url; events text/done,
JSON/poll fallback; same request_id để recover/replay, không double paid inference.
409 revision/key conflict,429 quota,503 storage/busy/config,422 validation; AI errors có thể
HTTP200+error/state, không coi success. Wrong/missing session ownership trả404.

PartnerContext fields source/reference/payment_status/mandatory_control/warning_message/
screening_requested. Demo receipt HMAC domain-separated expiry1h, context binding, không encrypted,
không payment token hoặc chống double-spend. Public session mode partner/context =>403.
Partner key blank=>503, incorrect=>401. Actual `.env` không đổi trong refactor.

## 7. Persistence, ownership và privacy

Existing PostgreSQL-compatible SQLAlchemy/psycopg storage thật: scam_sessions/state JSON,
scam_requests/replay, scam_counters/quota, llm_usage/accounting. Không schema migration/new tables.
State thêm optional partner/cognitive context, strategy/necessity và operational_metrics.
Paid inference phải sau SQL create/claim/checkpoint/budget reservation. Final save/usage settlement
tracked background, graceful drain; forced kill có thể mất pending state. Không bỏ durable guards.

Mock outcome có session nạp durable state, kiểm owner/reference/source và final result trước
partner policy; outcome lưu qua existing task. Fast-path không session nên không SQL history/metrics.
Mock outcomes completed_in_demo/partner_blocked/partner_verification_required/paused_by_demo_partner_policy/
user_paused/user_cancelled/user_declined_assistance/assistance_ended không verified fraud labels.

LocalStorage scammind.history.v2.<id> giữ owner token + metadata/receipt; sessionStorage active pointer.
Đây là browser profile, không identity người dùng/máy/cross-device. Người dùng chung profile có thể
đọc. Transcript/evidence lấy API owner-scoped. Demo bỏ consent checkbox, gửi consent=true khi
khởi tạo theo hành động user; partner_consent=false. Real partner vẫn theo consent contract.
Personal public state bỏ intelligence; sandbox/partner chỉ trả report khi partner_consent.

Retention mặc định7 ngày logical; purge batch100/phút. Delete xóa state/replay, usage anonymizes
session reference. Redaction heuristic secrets/labelled credentials/email/long numbers trước
persist/LLM; không full PII detector. Không log body/secrets/prompts/reasoning. No external tools/
URL browsing/OCR/image upload/payment actions in Core. Production tenant/auth/data agreement cần review.

## 8. Runtime, performance và UI source map

Native FastAPI/Uvicorn one worker, vanilla HTML/CSS/JS, optional esbuild dist build ignored.
client.js common shell; Simulator/scenario loader lazy. tokens.css source runtime palette/spacing/
type/motion; components.js/css reusable controls/safe renderer. app.js personal/history/router,
api-client.js transport, assessment.js shared renderer, simulator.js UI-only, integration.js copy.

Nunito700 display, Be Vietnam Pro body, Lora italic small accents; self-hosted licensed fonts.
Palette magenta/plum/blush, artwork conversation-glass/hero-ribbon riêng ScamMind. Không MoMo
embedded assets. Fixed nav, one-shot reveal750/900ms, bounded8 pointer verification marks,
ambient CSS/hover, reduced-motion/accessibility theo existing design. Không thêm animation engine.

Giữ model DeepSeek flash/thinking disabled, joint output2048, text64k/field, model input256KiB,
body512KiB. Không truncate evidence âm thầm. Provider35s/turn85s/request110s deadlines.
Memory rate60 visitor/session và600 IP mutations/min; SQL budget/concurrency atomic, ledger không reset.
Cache96sessions/target64MiB/TTL300s, one worker; bounded queue6active/12waiting/15s, pool3+2.
System prompt cache local, no cross-user result reuse; sequential optional. Không tuning số mới.

VPS2vCPU/3GB/30GB/200Mbps, VN/SG dự kiến, DB US East. Chưa host deploy hoặc SLO. Native startup
trước từng SQL timeout. Không thể chứng nhận latency/accuracy/production readiness từ source checks.

## 9. Research, evaluation và trạng thái

Research packages CASE/SCRIPTMIND/PreScam/Multi-Level Alignment vẫn offline độc lập; product
prompt-based EXTENSION, không import/promote reproduction. Cognitive guidance thêm Mental States,
APP CTA, ScamPilot; SMS-warning DOI mới xác minh bibliography, chưa full text. Nguồn/phạm vi đọc:
docs/research/COGNITIVE_DEFENSE_EVALUATION.md. Không claim hiệu quả hoặc dùng số paper như số product.

Proposed metrics: Manipulation Awareness, Safe Decision Rate, Independent Verification Rate,
Warning Relevance, Context Acquisition Efficiency, Interaction Cost, Legitimate Completion Rate,
Unnecessary Intervention Rate, Evidence Grounding Quality. Chưa benchmark/human study/LLM judge.
Operational fields runtime: question_count, provider attempts, completed logical calls, strategy,
turn duration; outcome source riêng. Không fraud-prevented KPI từ nút pause.

Đợt này: frontend build, Ruff source lint/format, mypy8 files, static screenshots desktop/tablet/
mobile. Preview chỉ fixture entry layout, không AI responses/SQL. Không suite/live inference/API/
DB provisioning/reset/quota reset/key-model-DSN changes/deploy/branch change/push. Chưa functional
acceptance revision này. Source changes cần controlled runtime checks sau authorization phù hợp.

## 10. Chạy và tiếp tục

```powershell
uv sync --locked --extra product
$env:PYTHONPATH='.'
./scripts/start_product.ps1
# Web http://127.0.0.1:8080 ; Swagger /docs
```

Launcher build nếu tools cài; build riêng `node scripts/build_frontend.cjs`. Không Docker.
Giữ `.env`/ledger; không in secrets. Với native startup SQL lỗi, cần sửa connectivity có kiểm soát,
không fake storage/provider. Partner key phải cấu hình backend riêng trước partner acceptance.

Trước real rollout: xác minh SQL roundtrip/SSE/replay/consent/outcomes/block tampering, controlled
DeepSeek quality/latency/usage; tenant/delegated auth, privacy/partner agreement, backup/TLS/native
host acceptance. Sau đó nghiên cứu cognitive metrics có methodology; không tự mở scope này.

Tài liệu chuẩn: AGENTS.md, docs/INDEX.md, docs/architecture/SYSTEM_ARCHITECTURE.md,
SANDBOX_ARCHITECTURE.md, docs/api/API_CONTRACT.md, docs/decisions/0015-cognitive-defense-partner-boundary.md,
docs/DEMO_GUIDE.md, docs/validation/COGNITIVE_DEFENSE_REVIEW.md. Source thực ưu tiên khi phát hiện drift;
cập nhật docs cùng code, bảo toàn user diff, không chuyển branch/push khi chưa yêu cầu mới.

Judge knowledge panel lấy amount, recipient_status, entered purpose và server/fixture payment_status thực tại thời điểm render; không suy ra hóa đơn, conversation hoặc truth chưa được chia sẻ. Các metadata description/known/observe/initialContext không dùng đã bỏ khỏi fixtures.
