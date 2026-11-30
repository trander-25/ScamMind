# Transaction Simulator và Mock Partner

Current boundary configuration: `DEMO_ENABLED=false` không đăng ký /v1/demo/* và không
import/khởi tạo Mock Partner module; Personal/partner REST + Core vẫn được đăng ký độc lập.
Default true cho website demo hiện tại. Không đổi `.env`; restart process để áp cấu hình.
Đây là source separation, chưa thực hiện runtime acceptance của chế độ tắt demo.
SSE draft nay lọc explicit payment guarantee/authorize/unblock bằng cùng regex reconciliation;
partner blocked có prefix giữ block. Guardrail heuristic, không bảo đảm ngữ nghĩa mọi câu.

2026-11-30, theo [ADR-0015](../decisions/0015-cognitive-defense-partner-boundary.md).
Source implemented; revision này chưa được runtime-validate với API/SQL/AI.

## Boundary

Phone là client của API, không gọi agent và không có AI Engine riêng. Mock Partner Adapter nhỏ
nằm trong FastAPI, JSON fixtures server-side, không financial DB. Accounts, balance, recipient
intelligence, blacklist, history, behavioral/risk signals, fraud detection, payment authorization,
blocking/execution/outcomes đều synthetic trong Sandbox. Không nối hệ thống thanh toán thật.

```mermaid
flowchart LR
    Phone[Phone Simulator] --> Mock[Mock Partner Adapter / synthetic fixtures]
    Mock --> Entry[Integration entry policy / zero LLM]
    Real[External partner backend] --> Partner[Authenticated Partner API]
    Partner --> Entry
    Entry -->|needed and consented| Session[Shared session and turn API]
    Partner --> Session
    Personal[Personal Protection] --> Session
    Session --> Core[ScamMind Core / JointTurn / evidence / advisory policy]
    Core --> Provider[Existing DeepSeek provider]
    Core --> SQL[Existing SQL sessions / usage]
    Core --> Guidance[Structured cognitive intervention]
    Guidance --> Phone
    Guidance --> Real
    Phone --> Outcome[Mock Partner outcome guard]
    Real --> Payment[Partner-owned payment controls and execution]
```

Thay demo bằng đối tác thật: thay UI/nguồn context/adapter, gọi `/v1/partner/entry`, rồi
`/v1/partner/sessions` sau consent khi cần AI. Messages/SSE/Core không đổi. Shared key chỉ
giữ backend; tenant isolation và delegated auth còn cần trước production.

## Entry semantics

| Input | Status | Calls / phiên |
| --- | --- | --- |
| Normal không sàng lọc | NOT_REQUIRED | Zero LLM, không phiên AI |
| Preventive chưa purpose | QUICK_SCREEN | Một câu hỏi tùy chọn, zero LLM |
| Routine choice chưa free text/purpose hoặc optional skip | SCREEN_COMPLETE | Zero LLM, không safety verdict |
| Context cần làm rõ / partner warning/control | AI_INTERVENTION_REQUIRED | Xin consent trước phiên/call |
| User xin hỗ trợ | USER_REQUESTED_HELP | Xin consent trước phiên/call |
| Partner blocked | PARTNER_BLOCKED | Không AI tự động; có thể xin hỗ trợ, vẫn blocked |

Block/mandatory được xét trước skip/routine choices. `recipient_status=unknown` không hủy block;
`known` không chứng minh an toàn. Browser gửi scenario ID, editable amount/purpose, user actions;
không được thay server flags. Signed receipt gắn context/reference, hạn một giờ; không payment token.

`/v1/demo/payment-outcome` kiểm receipt và owner nếu có session, flush/reload durable state trước
guard. Mandatory không có bypass. PAUSE_AND_VERIFY được demo partner tạm hoãn. User có thể pause,
cancel hoặc decline assistance, nhưng partner control giữ nguyên. Outcome session đi qua task lưu
hiện có; UI theo dõi persistence, không coi pending là đã lưu. Fast-path outcome không tạo SQL session.

## State flow

```mermaid
stateDiagram-v2
    [*] --> SELECT_RECIPIENT
    SELECT_RECIPIENT --> TRANSFER_FORM
    TRANSFER_FORM --> TRANSFER_REVIEW
    TRANSFER_REVIEW --> TRANSFER_OUTCOME: normal / server confirms mock outcome
    TRANSFER_REVIEW --> QUICK_SCREEN: optional preventive screen
    TRANSFER_REVIEW --> PARTNER_WARNING: partner warning / hard block
    TRANSFER_REVIEW --> AI_CONSENT: requested help
    QUICK_SCREEN --> DECISION: routine / optional skip
    QUICK_SCREEN --> AI_CONSENT: material context or user request
    PARTNER_WARNING --> AI_CONSENT: request explanation
    AI_CONSENT --> AI_PROCESSING: explicit consent
    AI_CONSENT --> TRANSFER_OUTCOME: decline assistance
    AI_PROCESSING --> COGNITIVE_INTERVENTION: purposeful question
    AI_PROCESSING --> DECISION: advisory guidance
    AI_PROCESSING --> ERROR: retain input / recover
    COGNITIVE_INTERVENTION --> EVIDENCE_UPLOAD: optional text
    EVIDENCE_UPLOAD --> AI_PROCESSING: share
    COGNITIVE_INTERVENTION --> AI_PROCESSING: answer / decline
    DECISION --> COGNITIVE_INTERVENTION: optional follow-up / new context
    DECISION --> TRANSFER_OUTCOME: partner confirms outcome
```

WALLET_HOME còn renderer compatibility; phiên mới bắt đầu chọn người nhận. ERROR/RATE_LIMITED
dùng request-status recovery, không tự inference retry. Draft SSE không kích hoạt payment action.

## Fixtures và UX

Source: `apps/api/mock_partner_scenarios.json`, server cached; frontend lazy GET `/v1/demo/scenarios`.
Nine inputs: cold, routine_screen, blocked, partial, full, risk, legitimate, insufficient, custom.
Role, scenario name, sample answers, knowledge labels (computed from transaction/status) chỉ để nhập vai; không gửi cho LLM.
Không hardcode AI verdict. Conversation/evidence chỉ gửi khi user chọn chia sẻ; sample answer chỉ
điền ô nhập, không submit. Form purpose đã được user xem/xác nhận là user-provided context.

Desktop phone trái, cards/role/partner knowledge/current contribution phải. Mobile native selector
trên, phone trước phần giải thích. Phone fit viewport trừ fixed header và measured toolbar;
nội dung dài cuộn bên trong. Native HTML components, không screenshot/iframe làm UI. Không sao chép
PII, logo, tài nguyên proprietary hoặc số liệu từ ảnh MoMo. Balance hiển thị là constant synthetic.

Consent AI processing/storage riêng optional report sharing, cả hai default unchecked. History dùng
session owner token; receipt demo ở local metadata. Session cũ thiếu receipt cần Replay cho outcome.

Judge knowledge panel lấy amount, recipient_status, entered purpose và server/fixture payment_status thực tại thời điểm render; không suy ra hóa đơn, conversation hoặc truth chưa được chia sẻ. Các metadata description/known/observe/initialContext không dùng đã bỏ khỏi fixtures.
