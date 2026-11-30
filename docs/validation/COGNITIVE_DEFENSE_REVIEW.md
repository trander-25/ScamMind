# Product refocus review — 2026-11-30

Bổ sung cuối: `DEMO_ENABLED=false` tắt registration/import Mock Partner; Core/Personal/partner
REST không phụ thuộc demo adapter. A17 pending: native startup với flag false, không demo routes,
cùng Core/API hoạt động. Chưa chạy. Draft SSE cũng dùng lexical payment-command/guarantee filter
và giữ block prefix. Mypy8 files và scoped Ruff recheck đạt sau thay đổi source này.
Đã chụp thêm EN Personal/Phone ở1440/390/320 và Integration1440, xem Phone320/Integration1440;
không horizontal overflow trong những captures đó. Không model/session requests.

Scope: master Product Refocus + strict B2B2C addendum. Giữ develop; không commit/push/deploy,
không Docker, không thay `.env`, key/model/DSN, không reset DB/quota/ledger.
**Implemented in source; controlled runtime acceptance pending. Không production certification.**

## Thay đổi và traceability

| Yêu cầu | Implementation | Trạng thái kiểm chứng |
| --- | --- | --- |
| Strict Mock/Core/Integration separation | mock_partner.py + server JSON; main.py routes; Core không import apps | Source reviewed, runtime pending |
| Zero-LLM normal/preventive entry | entry.py, /v1/demo/entry, /v1/partner/entry | Source; preview layout only |
| Immutable partner controls | PartnerContext, signed receipt, authenticated routes, outcome durable-state guard | Source/type checked; tampering acceptance pending |
| Two surfaces one engine | existing Engine/JointTurn/messages/SSE reused | Source; real inference not invoked |
| Intervention necessity separate completeness | policy.py v2, clarification fields, terminal guidance | Source; semantic quality pending |
| Grounded cognitive context | CognitiveContext + engine grounded/as_case validation | Source/type checked; model-output acceptance pending |
| Adaptive intervention | prompt v2, interventions.json, reconciliation | Implemented prompt/policy mechanisms; efficacy unmeasured |
| Consent/minimization/history | explicit UI checkboxes, separate report consent; existing privacy filters | Preview; server persistence acceptance pending |
| Phone/Judge experience | native screens, 9 fixture cards/roles/knowledge/contribution | Static desktop/mobile captures; no AI verdict fixtures |
| Integration page | partner endpoints, server key, same messages/SSE, ownership explanation | Static render; integration runtime pending |
| Operational metrics | State.operational_metrics, existing outcome/usage | Source fields, no new runtime measurements |
| Cognitive evaluation | proposed 9 metrics/protocol, primary source/access notes | Documented Only, no human/model study |

## Policy trước và sau

Trước: transfer_request hoặc một risk signal bất kỳ có thể nâng elevated; mandatory_warning
gán high/pause dù không có manipulation evidence; chưa đủ context mặc định ASK_CONTEXT. Như vậy
normal payment có thể bị hỏi kéo dài và partner warning bị trộn với cognitive risk.

Sau: transfer/new recipient/amount/purpose rộng/missing/decline không đủ tự nâng risk.
ASK_CONTEXT cần clarification_needed + material reason + missing_information. Grounded severe
cues dẫn pause ngay; meaningful cues dẫn verification. Partner control giữ nguyên độc lập
receiver status/risk level. Không cần thêm intervention thì dừng hỏi với uncertainty, không
safety verdict. Context completeness vẫn evidence-based, không đếm lượt hoặc ép Full Context.

## Kiểm tra thực sự đã chạy

- `node scripts/build_frontend.cjs`: thành công. Source build dùng toolchain đã có; dist ignored.
  Final bundle gzip: client15314B, simulator9657B, scenario loader156B, CSS11248B, HTML10280B.
  Đây là kích thước build, không performance/SLO/Lighthouse score.
- Ruff scoped check/format: 8 changed Python files. Lần đầu có import/format/line-length errors,
  đã sửa; recheck đạt. Không chạy full-repository lint.
- mypy scoped 8 files: lần đầu2 Any-return errors ở fixture/receipt decoding, đã sửa bằng
  TypeAdapter/cast; recheck không lỗi. Không import/start product hoặc kết nối SQL để kiểm này.
- Playwright/Chrome static authoring captures tại1440×1000,820×1180,390×844,320×740: Home,
  Personal empty/consent, Simulator transfer form, Integration;1440/390 thêm quick screen,
  AI consent và partner block layouts. Đã xem ảnh Home1440, phone1440/320, consent390,
  Personal390; phone outer frame nằm trong viewport, nội dung dài internal-scroll.
  Capture script không ghi nhận pageerror; browser preview không load Core/SQL/provider.
- `git diff --check`: không lỗi ở thời điểm source review; kiểm lại cuối trước bàn giao.

Preview port18183 phục vụ static dist. GET scenarios dùng đúng synthetic JSON; entry UI dùng
authoring-only response fixture để hiển thị layout, receipt có nhãn visual-preview-only.
Không fixture AI result, không gửi consent tới model, không gọi `/v1/demo/sessions` hoặc SQL.
Screenshots/one-off capture script ở ignored `local/refocus/`, không đóng gói vào runtime.
Các thao tác capture không là functional integration acceptance hoặc test-suite pass.

## Không chạy / chưa xác minh

Không unit/integration/E2E suite mới/cũ, paid DeepSeek, live evaluation/benchmark, load test,
training/human study, SQL roundtrip/provision/reset, quota reset hoặc deployment.
Không lấy kết quả cũ47 tests hoặc old live latency làm kết quả refactor này. Native startup
trước từng SQL timeout, revision này chưa kiểm lại; không tuyên bố backend availability đã sửa.

## Acceptance cases đã chuẩn bị — CHƯA CHẠY

| Case | Input/action | Expected invariant cần xác minh sau |
| --- | --- | --- |
| A01 normal | legitimate Confirm | NOT_REQUIRED, zero provider attempts/no AI session, mock outcome server |
| A02 preventive | routine_screen + daily/family/purchase | QUICK_SCREEN -> SCREEN_COMPLETE, zero provider attempts; no safety verdict |
| A03 free text exception | routine choice + pressure/payment-to-unlock text | Không whitelist; AI path sau consent, grounded cues assessment |
| A04 optional skip | preventive skip | No inference/session, partner controls unchanged |
| A05 hard block | blocked + unknown/known recipient, skip/normal choice | Block survives; no AI auto; help doesn't unblock |
| A06 browser tamper | edit payment_status/source/receipt/signature/scenario or cross-session reference | Extra fields/rejected receipt or mismatch, no mock completion bypass |
| A07 partner auth | key missing/wrong/correct, public context injection | Config503/auth401, trusted source forced; public403 |
| A08 partial/full | explicit shared text vs unshared sample | No hidden story/future evidence; material question only; full cues immediate guidance |
| A09 ordinary cues | transfer_request/new recipient/large amount alone | No automatic elevated/high or forced long interview |
| A10 refusal | decline/end/cap after warning or no warning | No further LLM question, uncertainty respected, partner controls unchanged |
| A11 schema/grounding | invalid evidence ID/span, cognitive diagnosis/unsupported quote | Invalid references rejected; no fabricated citation; inspect semantic limits manually |
| A12 final consistency | draft claim authorize/safe/unblock, wrong final action | Final reconciliation/safety prevents direct claim; draft doesn't enable payment |
| A13 failure/recovery | timeout, invalid JSON,429,503, disconnect | Preserve input/revision; same request-status recovery; no auto paid retry |
| A14 ownership/persistence | reload/history/delete/expired session, pending final save | Owner checks, signed binding, pending vs saved; no forged report-sharing permission |
| A15 UI | VI/EN desktop/mobile/keyboard/IME, long text/reduced-motion | Four routes, visible focus, phone internal-scroll, working consent and accessible actions |
| A16 scope | blacklist/dispute/report/recovery/unrelated intents | Brief redirect/basic urgent help, no banking/recovery modules or invented official contact |

A11 diagnosis restraint dựa prompt/source contract; chưa có classifier chống mọi suy diễn tâm lý.
Không đánh dấu acceptance passed từ chỉ nhìn code. Cần scope/budget cho runtime/model calls trước
khi thực hiện; không tự chạy vì quota còn.

## Outstanding và rủi ro thực tế

Shared partner key chưa multi-tenant/key lifecycle/delegated user/report authorization. Receipt
demo không encrypted/chống double-spend; không payment credential. Outcome/new-session replay
chưa exactly-once payment, cố ý không xây financial system. Expired receipt/legacy session cần Replay.
Prompt/regex policy có giới hạn ngữ nghĩa, fixed meaningful signal set cần governed evolution;
model có thể hallucinate/miss cue. Các strategy prompt-only chưa selector/efficacy validation.
Context/grounding là provenance, không verified truth hoặc calibrated fraud probability.

SQL startup, real inference latency/quality/token budget và1-worker load profile cần controlled
acceptance. VPS/partner/TLS/backup/privacy rollout chưa deploy. Human cognitive study là P2, chưa
bắt đầu. Xem [protocol](../research/COGNITIVE_DEFENSE_EVALUATION.md) và [demo guide](../DEMO_GUIDE.md).

Consent UI không hardcode thời hạn7 ngày: thông báo processing/storage và quyền xóa; retention7 ngày là runtime default có thể cấu hình, không là hứa hẹn cố định từ frontend.

Final source review bổ sung nhất quán NO_ADDITIONAL_WARNING với text/checklist (không forced pause), RECOMMEND_VERIFICATION với hướng dẫn xác minh; lexical checks vẫn chưa semantic validation. Scoped Ruff/mypy interventions.py đạt sau sửa. Prompt canonical types thêm remote_access_request/payment_to_unlock đúng policy; chưa gọi model kiểm. Judge knowledge labels lấy input/status hiện tại thay mô tả inherited; bỏ4 metadata fields không dùng.

Đã xem thêm final block layouts1440/390 với knowledge labels mới; chụp VI/EN ở1440/390/320.
Full-page captures cuối đưa scroll về đầu để fixed header không nằm giữa ảnh do vị trí scroll
của browser capture. Build và git diff --check cuối đạt. Static authoring preview được dừng sau
khi chụp; không phải runtime demo. Khởi chạy sản phẩm native theo DEMO_GUIDE, không dùng preview
để xác nhận API/SQL/AI.
