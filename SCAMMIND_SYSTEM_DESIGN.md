# ScamMind · System Design

| Thuộc tính | Giá trị |
| --- | --- |
| Ngày chốt tài liệu | 30/11/2026, giờ Việt Nam |
| Source được mô tả | Working tree `develop`, HEAD `7eaa876` cùng các thay đổi local đang có |
| Phạm vi | Web, integration API, Core AI, Mock Partner, persistence, security, vận hành, kiểm chứng và ranh giới mở rộng |
| Người đọc | Kỹ sư triển khai, backend đối tác, AI Coding Agent hoặc AI reviewer |
| Trạng thái tài liệu | Mô tả source hiện tại. Các thiết kế chưa có code nằm tại mục 15 và mang nhãn **Đề xuất**. |

Website public và local có thể chạy các revision khác nhau. Trong lần đối chiếu gần nhất, public có 9 fixture và partner entry API. Local có 12 fixture, thêm `payment-review`, `payment-status` và lịch sử giao dịch riêng. Các flow chi tiết trong tài liệu theo **bản local đang phát triển**. Smoke thật trước đó xác nhận local gọi DeepSeek và lưu PostgreSQL ở mục 14. [Audit hệ thống](SCAMMIND_SYSTEM_AUDIT.md) · [Báo cáo bản public](docs/validation/VPS_DEPLOYMENT_2026-11-30.md)

## Mục lục

1. Product scope và các bất biến
2. Kiến trúc tổng thể và dependency
3. Kiến trúc frontend
4. REST API và HTTP contract
5. Mô hình dữ liệu và state machines
6. Mock Partner và kiểm soát thanh toán
7. Thiết kế chi tiết Engine
8. Thiết kế prompt, grounding và policy
9. Persistence, concurrency và recovery
10. Provider, latency, capacity và ngân sách
11. Security, privacy và ownership
12. Vận hành native và quản lý lỗi
13. Hợp đồng tích hợp B2B2C
14. Kiểm chứng, research lineage và điều kiện nghiệm thu
15. Các quyết định còn mở và thiết kế đề xuất
16. Bản đồ source, checklist thay đổi và thuật ngữ

## 1. Product scope và các bất biến

### 1.1 Mục tiêu sản phẩm

ScamMind là **Context-Adaptive Cognitive Defense Engine** theo mô hình B2B2C. Chức năng cốt lõi là giúp người dùng hiểu áp lực, lời hứa hoặc căn cứ khiến họ tin một yêu cầu tài chính, rồi tự kiểm chứng qua kênh độc lập. Một đối tác thanh toán có thể nhúng trải nghiệm này tại thời điểm thích hợp trong sản phẩm của họ. Personal Protection cho phép người dùng chủ động mô tả tình huống. Transaction Simulator minh họa trải nghiệm khi một ví gọi dịch vụ, dùng dữ liệu tài chính hoàn toàn synthetic.

### 1.2 Ai sở hữu quyết định

| Đối tượng | Phạm vi sở hữu | Kết quả đưa ra |
| --- | --- | --- |
| Đối tác thanh toán | Tài khoản, người nhận, số dư, recipient intelligence, fraud monitoring, điểm rủi ro, xác thực, hold và chính sách thanh toán | Cho phép xác nhận, yêu cầu rà soát, tạm giữ, chặn, thực thi hoặc từ chối thực thi |
| ScamMind | Context, evidence, nhận diện dấu hiệu, câu hỏi thích ứng, giải thích, khuyến nghị xác minh, trạng thái phiên | Khuyến nghị tư vấn, câu hỏi tiếp theo, evidence references, hướng dẫn kiểm chứng |
| Người dùng | Nội dung họ chọn cung cấp, lựa chọn dừng/tạm hoãn và quyết định trong giới hạn do ví đặt | Bổ sung bằng chứng, tự xác minh và quyết định có tiếp tục hay không khi ví cho phép |
| Mock Partner | Các trách nhiệm của đối tác thanh toán trong Sandbox | Tín hiệu và kết quả giả lập để demo ngay cả khi chưa có đối tác |

Phạm vi sản phẩm của Core dừng ở advisory và lưu phiên. Payment execution, truy vấn blacklist thật, customer service của ngân hàng, thu hồi tiền và hồ sơ gửi cơ quan chức năng nằm ngoài runtime Core. `/v1/sessions/{id}/outcome` là ghi chú kết thúc nội bộ của phiên. OCR, tải ảnh và tự truy cập URL người dùng đưa vào chưa có luồng runtime. [ADR-0015](docs/decisions/0015-cognitive-defense-partner-boundary.md)

### 1.3 Yêu cầu chức năng

| ID | Yêu cầu | Thực thể xác minh |
| --- | --- | --- |
| FR-01 | Nhận mô tả tình huống hoặc bằng chứng dạng text bằng tiếng Việt/Anh. | `TurnInput`, `app.js`, `simulator.js` |
| FR-02 | Sàng lọc trước AI và bỏ được lượt hỏi khi đủ điều kiện fast path. | `resolve_entry`, `MockPartnerAdapter.entry` |
| FR-03 | Dùng một Core cho Personal, Simulator và authenticated partner session. | `create_app`, `start_session`, `Engine.turn` |
| FR-04 | Câu hỏi phản ánh điểm còn thiếu có thể đổi hướng dẫn. | `JointTurn`, `clarification_needed`, `Decision.action` |
| FR-05 | Dấu hiệu và nhận định cấu trúc tham chiếu bằng chứng có sẵn. | `Finding`, `grounded`, `reconcile` |
| FR-06 | Giữ quyền thanh toán tại đối tác trong toàn bộ hội thoại. | `PartnerContext`, `DemoPaymentState`, `MockPartnerAdapter.outcome` |
| FR-07 | Phân biệt phiên AI, lần thử thanh toán, trạng thái request và lịch sử. | Namespace browser, `State`, `Attempt`, `scam_requests` |
| FR-08 | Trả draft sớm, kết quả đã kiểm tra và trạng thái ghi bền vững. | SSE `text/done`, reply `persistence`, SQL checkpoint/final save |
| FR-09 | Cho mở lại hoặc xóa phiên theo đúng quyền sở hữu. | Owner token, SQL remove, lịch sử tách riêng |
| FR-10 | Tách mô phỏng đối tác khỏi runtime tích hợp thật. | `DEMO_ENABLED`, nhóm `/v1/demo/*` và `/v1/partner/*` |

### 1.4 Bất biến cần giữ khi sửa

| ID | Bất biến |
| --- | --- |
| INV-01 | Receiver risk, transaction risk, partner payment status, risk do Core nhận định và Context Level là các trục khác nhau. |
| INV-02 | HTTP client không thể nâng mức quyền thanh toán của attempt bằng cách gửi nhãn, risk flag, policy hoặc câu trả lời AI. |
| INV-03 | Hard block không có nhánh release trong Mock Partner. AI chỉ có thể tư vấn. |
| INV-04 | Fast path thanh toán thường không tạo phiên AI và không mở inference. |
| INV-05 | Câu chuyện ngầm, vai giám khảo và kết quả đích của fixture không được truyền tới model. |
| INV-06 | `evidence_id` và span trong `Finding` phải đối chiếu được trên nguồn sau redaction. Đúng span chưa có nghĩa đã xác minh sự kiện. |
| INV-07 | Session sửa/xóa dựa trên owner token, `revision` và idempotency. Request replay cùng payload không được biến thành lượt gọi model mới. |
| INV-08 | Mọi provider attempt thật đi qua reserve/usage ledger. Kết quả stream, kết quả cuối hợp lệ và SQL durability là ba mốc riêng. |
| INV-09 | `Decision.terminal=true` có thể chốt một khuyến nghị trong khi `State.status=active` vẫn cho phép cung cấp thêm thông tin. |
| INV-10 | Các chỉnh sửa/test trong research không thay inference path sản phẩm nếu chưa được tích hợp theo boundary. |

## 2. Kiến trúc tổng thể và dependency

### 2.1 System context

```mermaid
flowchart LR
    User["Người dùng tự kiểm tra"] --> Web["ScamMind web cùng origin"]
    Judge["Giám khảo dùng ví demo"] --> Web
    PartnerUser["Người dùng của đối tác"] --> PartnerApp["App thanh toán của đối tác"]
    PartnerApp --> PartnerBackend["Backend đối tác"]
    PartnerBackend -->|"REST và quyền backend"| API["ScamMind Integration API"]
    Web --> API
    API --> Core["ScamMind Core"]
    API --> Demo["Mock Partner trong Sandbox"]
    Core -->|"Structured model request"| AI["DeepSeek"]
    API --> DB[("PostgreSQL của ScamMind")]
    Core --> DB
    PartnerBackend --> PartnerData[("Tài khoản, risk và thanh toán của đối tác")]
```

Browser gọi API cùng origin. Backend đối tác gọi server-to-server. DeepSeek không nhận HTTP request trực tiếp từ browser. Sandbox gọi API mô phỏng cùng process. Cấu trúc hiện tại là modular monolith với SQL/provider bên ngoài. Mock Partner là adapter có lifecycle cùng API worker.

### 2.2 Container và component view

```mermaid
flowchart TB
    subgraph B["Browser"]
        App["app.js · shell và Personal"]
        Sim["simulator.js · ví demo"]
        Transport["api-client.js · async request, SSE, poll"]
        View["assessment.js + components.js"]
        App --> Transport
        Sim --> Transport
        App --> View
        Sim --> View
    end
    subgraph P["FastAPI / một native worker"]
        Filter["Host, Origin, body, timeout, rate limits"]
        Routes["Personal / Partner / Demo route groups"]
        Mock["MockPartnerAdapter + attempt ledger"]
        Entry["resolve_entry · zero-LLM routing"]
        Registry["InteractiveSessions · tasks, owner-scoped cache"]
        Engine["Engine · checkpoint, prompt, validation, turn result"]
        Guard["Grounding + decision policy + reconciliation"]
        Gateway["DeepSeekGateway · HTTP và usage"]
        Store["SQLAlchemy Store · transaction và ledger"]
        Filter --> Routes
        Routes --> Mock
        Routes --> Entry
        Mock --> Entry
        Routes --> Registry
        Registry --> Engine
        Registry --> Store
        Engine --> Guard
        Engine --> Gateway
        Engine --> Store
        Gateway --> Store
    end
    Transport --> Filter
    Gateway --> Provider["DeepSeek HTTPS"]
    Store --> SQL[("PostgreSQL TLS")]
```

### 2.3 Ownership theo module

| Boundary | Mã chính | Interface | State sở hữu |
| --- | --- | --- | --- |
| Web shell và Personal | `apps/web/app.js`, `boot.js`, `i18n.js` | Client routes, form, history | Active chat, local metadata, viewport và locale |
| Demo UI | `apps/web/simulator.js`, `simulator-scenarios.js` | Demo HTTP APIs và shared session APIs | UI phase, tiền/note draft, session/attempt token, receipt cache, history của ví |
| Composition | `apps/api/main.py` | `create_app(settings, store, provider)`, FastAPI `app` | Composition, lifecycle, API serialization, middleware |
| Transport và concurrency | `apps/api/interactive.py` | `create/load/register/submit/status/flush/remove` | Async tasks, RAM jobs, serialized token hashes và workflow state |
| Đối tác mô phỏng | `apps/api/mock_partner.py`, fixture JSON | Entry, status, review, outcome | Signed attempt, synthetic authorization, terminal outcome |
| Routing và AI | `pipelines/scammind/entry.py`, `engine.py`, `schemas.py` | `resolve_entry`, `Engine.turn`, `LLMProvider` | Typed State, evidence, intelligence, defense và decision |
| Chính sách và safety | `policy.py`, `interventions.py`, `safety.py` | `decide`, `reconcile`, redaction, text filters | Rule theo lượt; không có bảng tài chính |
| Provider | `pipelines/scammind/gateway.py` | `generate_structured`, stream, readiness | HTTP pool, semaphore, metrics, pending settlement |
| Persistence | `pipelines/scammind/storage.py` | Claim, save, replay, remove, quota | Bốn bảng SQL và transaction boundary |
| Nghiên cứu | `research/papers/*`, `evaluation/*` | Offline runner và shared contracts | Dataset manifests và research results, ngoài runtime sản phẩm |

FastAPI factory tự tạo `DeepSeekGateway`, `Store`, `Engine`, rồi `InteractiveSessions`. Có thể inject provider/store trong test. Factory từ chối injection nếu `APP_ENV=production`. Shared packages cung cấp contract/protocol và fake cho offline. Knowledge tích hợp nằm dưới `pipelines/scammind/knowledge`, nên Core không import các reproduction. [Dependency rules](docs/architecture/DEPENDENCY_RULES.md) · [Composition root](apps/api/main.py)

## 3. Kiến trúc frontend

| Route | Vai trò | Request khi mở | Request khi hành động |
| --- | --- | --- | --- |
| `/` | Trình bày sản phẩm, điều hướng | HTML, CSS/JS và asset local | Điều hướng sang Personal, Simulator hoặc Integration |
| `/protect` | Nhập câu hỏi, theo dõi chat, xem assessment và lịch sử | Khôi phục phiên nếu browser có active pointer | Tạo phiên, gửi message, theo dõi SSE, mở/xóa phiên, follow-up |
| `/sandbox` | Demo hành trình ví với các điểm dừng | Lazy load JS và GET fixture catalog | Entry, optional session/messages, review, outcome, history |
| `/developers` | Giải thích tích hợp đối tác | Markup và mẫu API | Chép mẫu cURL và điều hướng. Mẫu code không tự gọi API. |

`client.js` nạp shell, i18n, primitives, API client, assessment và motion. `boot.js` xác định view trước khi vẽ để tránh nháy nhầm trang. FastAPI chọn `apps/web/dist` ở lúc startup nếu build có sẵn, fallback source nếu chưa build. Build esbuild là artifact theo revision. `dist` không được sửa tay. UI người dùng dùng plain text, bullet và emphasis qua DOM nodes ở `components.js`; dữ liệu model không được đưa vào HTML thô.

### 3.1 Personal

User message được lặp tạm trên UI lúc gửi để thông tin có phản hồi tức thì. Browser chỉ tạo session khi có hành động cần gửi. Nếu mất kết nối sau khi đã nhận request ID, client giữ `pending`, khôi phục status trước khi tạo lượt mới. Assessment lấy dữ liệu từ state đã nhận. Suggested questions do model sinh cùng response và được safety kiểm tra, có thể trống khi kết thúc hoặc khi output không có gợi ý.

### 3.2 Simulator

Hành động chọn một trong sáu tình huống chính hoặc mở sáu tình huống bổ sung chỉ chuẩn bị fixture input. Người xem có thể đổi người nhận, số tiền và note, mở sheet nhãn người nhận, xem lại và xác nhận. Dialog trên mobile dùng cùng bộ chọn với desktop. Nút xác nhận ở dock dưới vùng cuộn. Phần trong ví gọi APIs qua shared client và đọc `payment` độc lập với assessment. History dialog mở receipt hoặc tải lại phiên đã có owner token. Outcome code có copy Việt/Anh và phiên cũ có thể được đọc từ JSON legacy.

### 3.3 Browser storage

| Key hoặc prefix | Phạm vi | Nội dung |
| --- | --- | --- |
| `scammind.language` | `localStorage` | Locale giao diện. |
| `scammind.history.v2.<session_id>` | `localStorage` | Metadata phiên chat, access token, thời gian và pending request. Loader chat loại các bản ghi Sandbox. |
| `scammind.active.v2` | `sessionStorage` | Active chat pointer cho tab đó. |
| `scammind.simulator.history.v1.<id>` | `localStorage` | Lịch sử ví. Phiên có AI có token và metadata. Giao dịch không AI có receipt từ Mock Partner và payload hiển thị tối thiểu. |
| `scammind.simulator.v1` | `localStorage` | Pointer đến mục history hiện tại của Simulator. |
| Legacy keys | Khi khởi tạo | Simulator chuyển metadata demo từ namespace chung sang namespace riêng. Cùng browser profile có quyền đọc lịch sử đã lưu. |

Metadata browser hỗ trợ chọn lại phiên. Nội dung hội thoại và kết quả AI gốc đọc theo owner API. Biên nhận fast path đã chốt vẫn có thể hiển thị khi attempt RAM hết hạn, qua snapshot browser. Cache này không tạo phiên mới hoặc thực thi lại thanh toán.

[Frontend architecture](docs/architecture/FRONTEND.md) · [Simulator source](apps/web/simulator.js) · [Personal source](apps/web/app.js) · [Transport](apps/web/api-client.js)

## 4. REST API và HTTP contract

### 4.1 Ownership và header

| Header | Ý nghĩa và điều kiện |
| --- | --- |
| `Content-Type: application/json` | Payload Pydantic, trường thừa bị từ chối ở product contracts. |
| `Prefer: respond-async` | Tạo phiên sớm hoặc queue lượt. Cùng endpoint session hỗ trợ đường đồng bộ nếu caller bỏ header. |
| `Authorization: Bearer <owner_token>` | Dùng với state, message, evidence, SSE timeline, delete và demo thao tác gắn phiên. Token có trong response tạo phiên. |
| `X-Partner-Key` | Chỉ backend đối tác gửi vào authenticated partner routes. `partner_auth` so sánh constant-time. |
| `Accept: text/event-stream` | Trên status URL để lấy draft `text` và final `done`. GET JSON cùng URL dùng polling/recovery. |
| `Origin` | Middleware so sánh với origin hiện tại cho POST/DELETE khi header xuất hiện. Server-to-server có thể không gửi header này. |

### 4.2 Danh mục endpoint

| Method và route | Điều kiện | Response chính và side effect |
| --- | --- | --- |
| GET `/health/live` | Public | Liveness process. |
| GET `/health/ready` | Public | Kiểm bảng session và probe model list. Cached probe khoảng 60 giây. |
| GET `/docs`, `/openapi.json` | FastAPI | Tài liệu contract. Một số demo response trả dictionary nên schema OpenAPI không mô tả hết fields runtime. |
| POST `/v1/sessions` | Consent, đúng mode | `state`, `access_token`. 201 hoặc 202 khi async. Từ chối `partner_context` và `mode=partner` ở public route. |
| POST `/v1/partner/entry` | Partner key | `EntryResult` có status và routing info. Không ghi thanh toán hoặc gọi model. |
| POST `/v1/partner/sessions` | Partner key, consent, context hợp lệ | Tạo session cùng Core, ép `mode=partner` và source `authenticated_partner`. |
| POST `/v1/sessions/{id}/messages`, `/evidence` | Owner, revision, idempotency | Xử lý lượt. Async trả 202 + `status_url`, đồng bộ trả kết quả sau xử lý. |
| GET `/v1/sessions/{id}` | Owner | Session snapshot. |
| GET `/v1/sessions/{id}/assessment` | Owner | `Decision`, Context Level và `Defense`. |
| GET `/v1/sessions/{id}/timeline` | Owner | Timeline stage, trạng thái và số đo nếu có. |
| GET `/v1/sessions/{id}/requests/{request_id}` | Owner | JSON status hoặc SSE. |
| POST `/v1/sessions/{id}/outcome` | Owner | Ghi nội dung kết thúc và đóng phiên. Đây là note nội bộ. |
| DELETE `/v1/sessions/{id}` | Owner | 204. Xóa session/request replay, tách association của usage. |
| POST `/v1/analyze` | Consent | Đường một lần, tự tạo session, xử lý turn đồng bộ và trả access token. |
| GET `/v1/demo/scenarios` | Demo enabled | Toàn bộ danh mục fixture synthetic. |
| POST `/v1/demo/entry` | Demo enabled, input hợp lệ | `entry`, `attempt_token`, projected `partner_context`, `payment`. |
| POST `/v1/demo/sessions` | Demo enabled, token, consent, `requires_ai` | Gắn đúng một AI session với attempt khi thành công. |
| POST `/v1/demo/payment-status` | Demo enabled, token attempt | `payment` và outcome của attempt. Đây là đọc trạng thái có token trong body. |
| POST `/v1/demo/payment-review` | Demo enabled, token và đúng trạng thái | Rà soát hoặc dừng hỗ trợ tự nguyện. Nhánh kết thúc hỗ trợ đã mở session cần owner token. |
| POST `/v1/demo/payment-outcome` | Demo enabled, token, permission và owner nếu có session | Mock outcome. Có thể kèm `outcome_status_url` để theo dõi ghi phiên. |

`public(state)` bỏ `intelligence` khi mode personal hoặc partner consent false. Assessment gồm các field tư vấn đã chọn. Một response final có thể dùng HTTP thành công ở transport và chứa `result.error` trong turn. Caller phải kiểm nội dung status envelope cùng status code.

### 4.3 Ví dụ giao thức một lượt Personal

Các giá trị ID, token và văn bản trong ví dụ là placeholder hoặc dữ liệu minh họa.

```http
POST /v1/sessions
Content-Type: application/json
Prefer: respond-async

{"mode":"personal","consent":true,"partner_consent":false}
```

HTTP 202 tạo phiên sớm, kèm `state.session_id`, `state.revision=0`, `access_token` và `persistence=pending`. Frontend giữ access token ở metadata lịch sử của browser profile.

```http
POST /v1/sessions/<session-id>/messages
Content-Type: application/json
Authorization: Bearer <owner-token>
Prefer: respond-async

{"revision":0,"request_id":"demo-request-001","language":"vi","text":"Một người tôi mới quen nhờ chuyển tiền. Tôi nên kiểm chứng bằng cách nào?"}
```

```http
HTTP/1.1 202 Accepted
Preference-Applied: respond-async
Location: /v1/sessions/<session-id>/requests/demo-request-001
```

```json
{
  "status": "running",
  "request_id": "demo-request-001",
  "status_url": "/v1/sessions/<session-id>/requests/demo-request-001"
}
```

Client stream từ `status_url` bằng owner token. Draft là cumulative text đã qua kiểm tra theo câu. Final chứa toàn bộ envelope và phiên bản state được phép hiển thị. Ví dụ sau chỉ minh họa framing.

```text
event: text
data: {"text":"Hãy kiểm chứng qua một kênh bạn đã biết."}

event: done
data: {"status":"complete","result":{"state":{"revision":1,"status":"active","context_level":"PARTIAL_CONTEXT"}},"persistence":"pending","draft_text":""}
```

Sau `done`, sử dụng GET JSON để xác nhận `saved`. Khi đọc durable và cache đã evict, envelope từ SQL có thể thiếu field `persistence` vì hàng `complete` đã lưu. Khi stream mất, client polling URL cũ và đồng bộ revision. [API contract](docs/api/API_CONTRACT.md)

## 5. Mô hình dữ liệu và state machines

### 5.1 Domain model runtime

| Kiểu | Trường mang ý nghĩa chính | Nơi cấp dữ liệu |
| --- | --- | --- |
| `SessionInput` | `mode=personal/sandbox/partner`, `trigger=user_triggered/risk_triggered/preventive`, `consent`, `partner_consent`, `transaction`, `partner_context` | Client tạo Personal, Mock Partner gắn Sandbox, authenticated API gắn Partner |
| `Transaction` | `amount` số hữu hạn >=0 hoặc null, `currency` tối đa 8 ký tự, `purpose` tối đa 2.000, `recipient_status=unknown/known/reported`, `new_recipient`, `behavioral_anomaly`, `mandatory_warning` | Transaction context theo route. Demo có validation amount bổ sung. |
| `PartnerContext` | `source=mock_partner/authenticated_partner`, `reference` 1–100, `payment_status=allowed/warning/blocked`, `mandatory_control=none/verify_with_partner`, `warning_message` tối đa 500, `screening_requested` | Tầng integration. Snapshot tại lúc tạo session. |
| `TurnInput` | `revision>=0`, `request_id` 8–100 ký tự bắt buộc, `text`/ `external_conversation` tối đa 64.000 ký tự mỗi field, `language=vi/en`, `decline`, `end_session` | Caller gửi với owner token. |
| `Evidence` | `evidence_id` UUID, source type/reference, content, verification/limitations | Backend tạo từ input. Source kinds là user report, external conversation, partner provided. Evidence trong Core mang `unverified`. |
| `Finding` | `type`, `evidence_id`, `excerpt` 1–1.000 ký tự | Model đề xuất. Backend kiểm ID/span và dùng loại signal trong policy. |
| `Intelligence` | Facts, risk signals, manipulation hypotheses, categories, ordinary explanations, conflicts, gaps, crime script/progression hypotheses, uncertainty và coverage | Một vai trò của JointTurn hoặc bước đầu của sequential. |
| `CognitiveContext` | Mục đích, quan hệ, căn cứ tin, lợi ích kỳ vọng, áp lực, đe dọa, giữ bí mật, tình trạng xác minh, giả định chưa giải quyết | Evidence-backed fields từ model. |
| `Defense` | `message` 1–2.500 ký tự, tối đa 4 quick replies trong schema, `question_key`, tối đa 12 evidence references, 5 checklist, lý do xin thêm evidence, 3 suggested questions | Vai trò hỗ trợ. Simulator hiển thị tối đa 3 quick replies. |
| `JointTurn` | `Defense` + `intelligence` trong cùng JSON object | Một lần gọi LLM trong cấu hình local theo joint. |
| `Decision` | `policy_version=2.0`, `risk_level`, `assessment_status`, `action`, `terminal`, `summary`, `intervention_required`, `intervention_strategy` | Tính từ code sau validation. |
| `State` | Session ID, revision, `processing`, `status=active/completed`, input, context level, evidence, messages, questions asked, intelligence, decision, defense, timeline, outcome, metrics | Snapshot trong RAM và PostgreSQL. |

Core schema khai báo `extra=forbid`. Adapter output của LLM chỉ có một ngoại lệ có kiểm soát cho field dư, được nêu ở mục 8. Typed schema hôm nay chưa chuẩn hóa mọi category của research và chưa version hóa đầy đủ từng enum dưới dạng external partner DTO.

### 5.2 Các chiều trạng thái

| Chiều | Giá trị | Cơ chế chuyển | Cách UI dùng |
| --- | --- | --- | --- |
| Receiver Risk của ví | `green/yellow/red/unknown` | Fixture hoặc nguồn đối tác tương lai | Nhãn người nhận và giải thích |
| Transaction Risk của ví | `normal/suspicious/high_risk/unknown` | Fixture ở Sandbox | Chỉ báo giao dịch và routing thuộc ví |
| Payment Status của Sandbox | `allowed/review_required/temporarily_held/blocked` | Mock Partner, review một lần theo fixture | Nút có thể xác nhận, rà soát, tạm giữ hoặc chặn |
| Partner Payment Status trong Core | `allowed/warning/blocked` | Project vào `PartnerContext` lúc mở session | Tín hiệu cho policy/LLM, không phải trạng thái execution |
| Core Risk Level | `unknown/low/elevated/high` | Policy theo grounded signals và đánh giá | Khuyến nghị, không cấp quyền gửi tiền |
| Context Level | `LIMITED_CONTEXT/PARTIAL_CONTEXT/FULL_CONTEXT` | Evidence, purpose và coverage | Mức đầy đủ của bối cảnh, độc lập mức rủi ro |
| AI Session Lifecycle | `active/completed` và `processing` | Engine/store, user close, turn limit | Có thể gửi tiếp hay chỉ xem history |
| Request Lifecycle | `running/complete/not_found` ở status API | RAM job + SQL replay | Streaming, hồi phục sau reload |
| Persistence | `pending/saved/failed/not_started` ở RAM | Create, claim, save, queue wait | Phân biệt thấy kết quả với ghi bền vững |

`confirmation_ready` là cờ shortcut cho attempt đã `allowed`, chưa chốt và không cần AI, với entry đã đủ điều kiện. Một nhánh có AI có thể xác nhận qua điều kiện backend `State` cuối cùng. UI không dùng cờ này để tự kết luận mọi trường hợp có thể thanh toán.

### 5.3 Session state machine

```mermaid
stateDiagram-v2
    [*] --> Active: create and owner token
    Active --> Queued: accept async turn
    Queued --> Active: queue wait expired
    Queued --> Processing: SQL claim and input checkpoint
    Processing --> Active: advisory result or validation error saved
    Processing --> Completed: explicit end, decline or turn limit
    Processing --> Active: stale request recovered after lease
    Active --> Deleted: owner delete or retention purge
    Completed --> Deleted: owner delete or retention purge
    Deleted --> [*]
```

Queued là trạng thái vận hành trong RAM, `processing` là flag snapshot. Context Level và advisory `terminal` có thể thay đổi khi phiên còn active. Recovery với expired lease chốt request gián đoạn và xóa response hiện hành của lượt đó. Một lượt thất bại validation có thể đã ghi user evidence từ checkpoint.

[Schemas](pipelines/scammind/schemas.py) · [Input routing](pipelines/scammind/entry.py) · [Store](pipelines/scammind/storage.py)

## 6. Mock Partner và kiểm soát thanh toán

### 6.1 Định tuyến sàng lọc

Với `resolve_entry` dùng trong partner entry, thứ tự là hard block, warning/mandatory, user requested help, kiểm tra xem có screening, explicit skip, routine purpose, có text/purpose cần làm rõ, hoặc hỏi nhanh. Nhóm routine choice là `daily/family/purchase` khi không có free text và transaction purpose. Một lựa chọn `work/investment/other` hoặc nội dung mới có thể kích hoạt AI khi đang screening. Một explicit skip chỉ bỏ câu hỏi tùy chọn trong nhánh được phép.

Mock Partner chạy qua `resolve_entry` cho status allowed. Với `review_required/temporarily_held/blocked`, adapter trả trạng thái do ví chỉ định và chỉ yêu cầu AI nếu người dùng chọn hỗ trợ. Rà soát của ví có thể diễn ra theo thiết kế mock mà không gọi model. Điều kiện review/hold/block vẫn tồn tại sau khi AI trả lời.

### 6.2 Attempt token và binding

1. Catalog loads một lần theo process. Backend tra fixture bằng `scenario_id`. `DemoEntryInput.amount` là float hợp lệ có bound dương và tối đa 25 triệu VND, sau đó server yêu cầu số nguyên và `amount + fixture.fee <= fixture.balance`. Purpose được redaction trước lưu.
2. Tạo `Attempt` với ID `demo_<uuid-hex>`, fixture, transaction snapshot, Legacy PartnerContext, trạng thái hiện hành, expiry, cờ review/assistance và terminal outcome. Ledger là `OrderedDict` bên trong một worker. Attempt hết hạn sau 3.600 giây. Khi tạo attempt mới, mục cũ hết hạn có thể được dọn. Giới hạn 4.096 mục còn giữ.
3. Token v2 ký HMAC theo vùng dùng riêng trên tham chiếu opaque. Decode kiểm chữ ký, tồn tại và expiry. Payload của token chỉ tham chiếu đến attempt trong RAM.
4. Entry tiếp theo phải khớp scenario, amount và purpose đã redaction. Entry thay đổi routing bị từ chối nếu attempt đã chốt, cần AI, gắn session hoặc đã review theo điều kiện adapter.
5. Khi tạo phiên, một attempt chỉ reserve một session ID. Nếu startup session thất bại ngay trong request, route có nhánh release reservation. Outcome check state có cùng session ID, reference và source `mock_partner`.

### 6.3 Demo payment state machine

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> TransferReview: nhập số tiền hợp lệ
    TransferReview --> OptionalScreen: preventive
    TransferReview --> Ready: giao dịch thường
    TransferReview --> PartnerReview: review required
    TransferReview --> TemporarilyHeld: mock hold
    TransferReview --> HardBlocked: mock block
    TransferReview --> Advisory: yêu cầu ScamMind
    OptionalScreen --> Ready: routine answer hoặc skip được phép
    OptionalScreen --> Advisory: cần làm rõ
    PartnerReview --> Ready: ví cấp quyền
    TemporarilyHeld --> Ready: ví cấp quyền
    PartnerReview --> Advisory: hỗ trợ tùy chọn
    TemporarilyHeld --> Advisory: hỗ trợ tùy chọn
    HardBlocked --> Advisory: chỉ tư vấn
    Advisory --> PartnerReview: vẫn còn kiểm soát
    Advisory --> TemporarilyHeld: ví vẫn giữ
    Advisory --> HardBlocked: ví vẫn chặn
    Advisory --> Ready: điều kiện ví và state đầy đủ
    Advisory --> Paused: ưu tiên dừng để xác minh
    Ready --> Completed: mock execution thành công
    Ready --> Failed: fixture execution thất bại
    PartnerReview --> Cancelled: người dùng dừng
    TemporarilyHeld --> Cancelled: người dùng dừng
    HardBlocked --> Cancelled: người dùng dừng
```

Sơ đồ biểu diễn cả bước giao diện và quyền. `Advisory` là trạng thái tương tác. Nó không thay đổi các field quyền của ví. `HardBlocked` vẫn được giữ trong Attempt khi đang ở UI Advisory.

### 6.4 Quy tắc review và outcome

| Hành động | Điều kiện server | Trạng thái sau thao tác |
| --- | --- | --- |
| `payment-status` | Attempt token còn hạn | Trả `payment` và `outcome`, không mở model. |
| `partner_review` | Trạng thái `review_required` hoặc `temporarily_held`, chưa có terminal outcome | Ghi review một lần và gán `review_outcome` từ fixture. Lặp lại đọc kết quả đã ghi. |
| `end_optional_assistance` | Ví `allowed`, hỗ trợ tự nguyện, binding đúng, không đang xử lý và không có `PAUSE_AND_VERIFY` ngăn bỏ qua | Tắt `requires_ai` cho attempt. Nếu đủ điều kiện, entry chuyển tới `PARTNER_AUTHORIZATION_PENDING`. |
| `complete` khi blocked | Token hợp lệ, bảo vệ binding | `partner_blocked`. Không đóng theo kết quả thành công. |
| `complete` khi review/hold | Token hợp lệ, bảo vệ binding | `partner_verification_required`. Người dùng phải xử lý bước ví trước. |
| `complete` sau AI | Ví `allowed`, state đúng session/owner, không processing, có final response và decision terminal hoặc completed | Nếu decision `PAUSE_AND_VERIFY`, mock policy tạm hoãn. Nếu đủ điều kiện còn lại, mô phỏng execution. |
| `complete` không AI | Ví `allowed` và entry đã `NOT_REQUIRED`, `SCREEN_COMPLETE` hoặc `PARTNER_AUTHORIZATION_PENDING` | `completed_in_demo` hoặc `failed_in_demo` theo fixture. |
| `pause/cancel/decline/end` | Attempt/binding hợp lệ, chưa chốt action khác | Outcome tương ứng. Quyền ví vẫn thuộc Mock Partner. |
| Lặp action đã chốt | Cùng attempt và action | Trả cùng kết quả. Action khác trên attempt đã chốt bị từ chối. |

Nếu outcome gắn session AI đang active, route có thể gọi tracked task kết thúc phiên với request ID ổn định dựa trên attempt reference. Kết quả từ ví được lưu dưới dạng code ở `State.outcome`. Outcome code không được đưa lại làm user evidence. UI map code sang biên nhận và lọc cách hiển thị JSON legacy. Phase hoàn tất thanh toán không cần chờ accounting của một lượt AI cũ nếu session đã durable theo điều kiện route.

### 6.5 Fixture catalog đang chạy ở local

| ID | Receiver Risk | Transaction Risk | Payment Status ban đầu | Chi tiết đặc biệt |
| --- | --- | --- | --- | --- |
| `legitimate` | green | normal | allowed | Fast path chia tiền ăn |
| `routine_screen` | green | normal | allowed | Optional screening, thường kết thúc bằng routine choice |
| `cold` | green | normal | allowed | Optional screening, thử ngữ cảnh phí nhận việc |
| `risk` | green | suspicious | review_required | Kết quả review mock là allowed |
| `yellow` | yellow | normal | allowed | Tự xác minh hoặc yêu cầu hỗ trợ |
| `partial` | yellow | normal | allowed | Có vài tin nhắn mẫu để tự chọn chia sẻ |
| `full` | yellow | normal | allowed | Có đoạn thông tin mẫu dài hơn để tự chọn chia sẻ |
| `insufficient` | yellow | normal | allowed | Có thể từ chối bổ sung ngữ cảnh |
| `held` | red | high_risk | temporarily_held | Review mock có thể chuyển sang allowed. Xác nhận riêng sau đó. |
| `blocked` | red | high_risk | blocked | Không được review mở chặn. Có thể xin hướng dẫn. |
| `failed` | green | normal | allowed | Mock execution trả thất bại |
| `custom` | unknown | unknown | allowed | Tự nhập tình huống. Unknown risk không đổi quyền đã được Mock Partner fixture gán. |

Một tên fixture như `full` hoặc `insufficient` chỉ dẫn giám khảo cách trải nghiệm. Context Level được Core tính theo evidence thực đã nhận. Outcome tài chính luôn synthetic. [Adapter](apps/api/mock_partner.py) · [Catalog](apps/api/mock_partner_scenarios.json) · [Kiến trúc Sandbox](docs/architecture/SANDBOX_ARCHITECTURE.md)

## 7. Thiết kế chi tiết Engine

### 7.1 Sequence của một lượt async thật

```mermaid
sequenceDiagram
    participant UI as Browser
    participant API as FastAPI
    participant Jobs as InteractiveSessions
    participant E as Engine
    participant SQL as PostgreSQL
    participant G as DeepSeekGateway
    participant Model as DeepSeek
    UI->>API: Create session, Prefer respond-async
    API->>Jobs: Create cache entry and schedule SQL create
    API-->>UI: 202, State revision 0 and owner token
    Jobs->>SQL: Persist session and owner hash
    UI->>API: POST message with revision and request_id
    API->>Jobs: Authorize and enqueue once
    API-->>UI: 202 and status_url
    UI->>API: GET status_url as SSE
    Jobs->>E: Wait creation, prior turn and execution slot
    E->>SQL: Atomic claim and input checkpoint
    E->>G: JointTurn structured request
    G->>SQL: Reserve cost and concurrency
    G->>Model: POST completions with SSE
    Model-->>G: Completion deltas and usage
    G-->>E: Partial message, then JSON final
    E-->>Jobs: Safe sentence draft
    API-->>UI: SSE text
    E->>E: Validate, ground, decide and reconcile
    E-->>Jobs: Publish final with pending persistence
    API-->>UI: SSE done
    E->>SQL: Final state and replay in one transaction
    G->>SQL: Settle observed usage asynchronously
    UI->>API: GET status_url JSON
    API-->>UI: Complete and saved, or durable replay
```

Vị trí settle usage trên sơ đồ thể hiện task độc lập. Task có thể chạy trước hoặc sau thời điểm final result được ghi. Với turn đồng bộ, endpoint lấy durable state và trả kết quả sau khi `Engine.turn` hoàn tất. Với session creation đồng bộ, API đợi SQL create trước khi trả 201.

### 7.2 Input preparation và quyền truy cập

1. API dùng owner token để đọc RAM hoặc SQL. Body validation được thực hiện trước khi Engine nhận turn.
2. Engine tạo fingerprint SHA-256 từ normalized `TurnInput`. Kiểm thông tin mới, gồm text, external conversation, stop/decline, hoặc transaction context đủ trong turn đầu.
3. Tạo snapshot prepared với revision mới và `processing=true`. Redact text và external conversation, gắn `Evidence` với `source_reference=request_id`. Purpose tại lúc mở phiên có thể tạo nguồn `transaction.purpose`. User message nằm trong session state.
4. Transaction claim quyết định replay, conflict hoặc mở record running và checkpoint. Replay đã complete trả snapshot cũ của chính request, không mở provider call.
5. Xác định stop khi `end_session`, `decline` hoặc tới giới hạn user messages. Nhánh stop dùng intelligence có sẵn hoặc context không đủ và câu kết thúc deterministic. Các rule rủi ro đã có vẫn đi trước rule `END_SESSION`.

### 7.3 Model input

System prompt được cache theo task, locale và schema. Prompt đọc file trong `prompts`, thêm research guidance và intervention library, sau đó thêm JSON Schema. User message gửi tới provider là object serialize. Các field chính gồm transaction, evidence ID/source type/content, topics đã hỏi, context level, tối đa ba assistant message gần nhất, previous assessment nếu có và trusted partner snapshot nếu có. Đây là mẫu minh họa tối thiểu, không phải toàn bộ payload.

```json
{
  "transaction": {
    "amount": 85000,
    "currency": "VND",
    "recipient_status": "unknown",
    "new_recipient": true
  },
  "evidence": [
    {
      "evidence_id": "11111111-1111-4111-8111-111111111111",
      "source_type": "user_reported",
      "content": "Người liên hệ yêu cầu tôi đóng phí giữ chỗ trong hôm nay."
    }
  ],
  "questions_asked": [],
  "context_level": "LIMITED_CONTEXT",
  "recent_messages": []
}
```

JointTurn dùng một model call để tạo Intelligence và Defense. Sequential mode có hai bước. Intelligence được validate và tạo Decision trước khi gửi sang conversational task. Model không nhận session owner token, hidden scenario metadata, expected outcome, danh sách full fixtures hoặc secret cấu hình. DeepSeek chỉ nhận context cần để trả lời, nhưng express purpose/evidence do người dùng nhập vẫn có thể mang dữ liệu cá nhân.

### 7.4 Commit cuối lượt

Sau parse và validation, Engine cập nhật state, nạp decision/response, append message assistant đã lọc, cập nhật metrics và đặt `processing=false`. Output shape `{"state": ...}` có thể kèm `error`, `error_code` và message giải thích. Callback nhận final snapshot trước SQL save. Khi queue không gửi được model hoặc store không thành công, registry tạo envelope lỗi phù hợp. Provider lỗi không được thay bằng kết quả phân tích dựng sẵn.

[Engine](pipelines/scammind/engine.py) · [Gateway](pipelines/scammind/gateway.py) · [Interactive registry](apps/api/interactive.py)

## 8. Thiết kế prompt, grounding và policy

### 8.1 Prompt và output responsibilities

| Task | Hướng dẫn chính | Giới hạn |
| --- | --- | --- |
| Joint | Một JSON object, `message` đầu, câu mở đầu ngắn, hỏi đúng một điểm hoặc kết luận có căn cứ | Schema ràng buộc chiều dài ký tự và số phần tử. Word budget tiếng Việt/Anh chủ yếu từ prompt. |
| Intelligence | Nhận diện premise, dấu hiệu thao túng, giải thích thường, điểm chưa rõ. Quote phải exact. | Crime script và progression là giả thuyết nếu có bằng chứng. |
| Conversational | Chọn wording, question/checklist và hướng dẫn độc lập ở cấu hình sequential | Decision và intelligence đã có được gửi vào task. |
| Knowledge guidance | Active reflection, consider the opposite, perspective taking, cognitive pause, independent verification, abstention và escalation | Một phần chỉ là prompt guidance. Các bước có biểu hiện deterministic nằm trong policy/reconcile. |

`message` ưu tiên ngắn và thực dụng vì DeepSeek stream từ field đầu. Prompt yêu cầu tránh tự nhận đã xác minh tài khoản, odds dựng sẵn, nhắc lộ bí mật hoặc hướng dẫn đưa tiền. UI formatter hỗ trợ bullet/emphasis và hiển thị gợi ý riêng.

### 8.2 Chuỗi validation

| Bước | Kiểm thực tế | Hành vi khi không đạt |
| --- | --- | --- |
| Provider response | Finish reason phải là `stop`, nội dung không rỗng | `incomplete_output` hoặc mã lỗi provider. |
| Pydantic JSON | Kiểu, enum, required fields và shape | Validation error. Nếu tất cả lỗi thuộc `extra_forbidden`, adapter có thể bỏ field dư, validate lại, ghi path. |
| Canonicalize quote | Case-insensitive match duy nhất có thể khôi phục span nguyên văn | Span khác nghĩa, nhiều match hoặc thiếu ID không được sửa thay. |
| Optional hypotheses | Kiểm support trước | Bỏ manipulation hypothesis tùy chọn thiếu support và ghi số lượng quarantine. |
| Core grounding | Mọi facts, risk signals, context coverage và cognitive findings phải có `evidence_id` và exact substring hiện có | `ungrounded evidence reference` làm lượt lỗi. |
| Defense references | Tất cả ID tham chiếu phải tồn tại | `invalid defense reference`. |
| Text safety | Kiểm message, quick replies, suggested questions, verification checklist và optional evidence reason | Regex có thể chặn URL, số dài, API key và lời mời cung cấp bí mật. Lượt trả lỗi, đầu vào đã checkpoint. |
| Reconciliation | Sửa mâu thuẫn với decision, giữ hard block, bổ sung xác minh khi cần, bỏ quick reply ngoài nhánh hỏi | Không gọi model lần nữa cho bước này. |
| Final defense | Kiểm message đã reconcile và duplicate `question_key` | Lượt lỗi nếu còn text không an toàn hoặc cùng key câu hỏi. |

Exact quote cho phép truy ngược dữ kiện. Label tín hiệu và ý nghĩa còn phụ thuộc inference cùng rule. Ngữ nghĩa phủ định, gián tiếp và timeline dài vẫn cần đánh giá ngoài structural validation.

### 8.3 Context Level

- `LIMITED_CONTEXT` là trạng thái khởi đầu. Nếu chưa biết mục đích và chưa có external conversation thì rule có thể giữ limited.
- Có evidence nhưng chưa đủ bốn chiều có thể đưa phiên sang `PARTIAL_CONTEXT`.
- `FULL_CONTEXT` cần vừa có purpose vừa sufficient. Có `context_coverage` thì bốn nhóm `purpose/request/requester/circumstances` phải cùng được phủ để tính sufficient. Nếu field optional này vắng, cờ model còn được dùng.
- Context đủ không bằng xác minh độc lập. Trường hợp có áp lực đã grounded có thể cần dừng ngay từ bối cảnh hạn chế.

### 8.4 Decision policy theo thứ tự

| Thứ tự | Điều kiện | Action và strategy |
| --- | --- | --- |
| 1 | Credential request, hoặc có tổ hợp `urgent × financial` | `high`, `PAUSE_AND_VERIFY`, `cognitive_pause` |
| 2 | Có tín hiệu đáng quan tâm grounded như upfront payment, pressure, secrecy, impersonation, remote access request hoặc payment to unlock | `elevated`, `RECOMMEND_VERIFICATION`, `independent_verification` |
| 3 | Stop khi chưa có nhánh ưu tiên cao hơn | `END_SESSION`, risk `unknown` |
| 4 | Partner blocked hoặc mandatory control khác none | `RECOMMEND_VERIFICATION`, risk `unknown`, `human_escalation` |
| 5 | Transaction mandatory warning hoặc partner warning | `RECOMMEND_VERIFICATION`, risk `unknown`, `independent_verification` |
| 6 | `clarification_needed`, reason có nội dung và có missing information | `ASK_CONTEXT`, `context_acquisition` |
| 7 | Các nhánh còn lại | `NO_ADDITIONAL_WARNING`, `abstention`, low chỉ khi sufficient context và có benign explanation |

`urgent` gồm time pressure, threat, secrecy, impersonation. `financial` gồm upfront payment, transfer request và credential request. Chỉ có transfer request không tự nâng rủi ro. Reconcile có thể chuyển strategy sang active reflection khi có trust basis hoặc consider the opposite khi có các cách giải thích trái nhau. Một decision terminal thường vẫn để session active nếu không có stop. Trong phần UI, session active vẫn cho phép điều chỉnh kết luận khi người dùng có evidence mới.

### 8.5 Draft so với final

Gateway đọc SSE từ DeepSeek và chỉ decode prefix của `message` nếu đứng đầu object. Core đợi câu hoàn chỉnh, chạy text safety và lọc mâu thuẫn về xác nhận thanh toán trước khi đưa ra draft. Prefix cho flow có block hoặc warning làm rõ trạng thái bảo vệ. Sau parse phần còn lại, final qua full validation, grounding và reconcile. Vì vậy draft có thể đến trước khi server biết toàn bộ `Intelligence`; chỉ dùng final khi cần quyết định gọi bước tiếp theo.

[Joint prompt](pipelines/scammind/prompts/joint.md) · [Policy](pipelines/scammind/policy.py) · [Safety filter](pipelines/scammind/safety.py) · [Reconcile](pipelines/scammind/interventions.py)

## 9. Persistence, concurrency và recovery

### 9.1 Logical ERD

```mermaid
erDiagram
    SCAM_SESSIONS ||--o{ SCAM_REQUESTS : tracks
    SCAM_SESSIONS o|--o{ LLM_USAGE : associated_when_present
    SCAM_SESSIONS {
        string id PK
        string owner
        int revision
        float expires
        json state
    }
    SCAM_REQUESTS {
        string id PK
        string session_id
        string fingerprint
        string status
        json response
        float created
    }
    SCAM_COUNTERS {
        string id PK
        int calls
        float cost
    }
    LLM_USAGE {
        string id PK
        string session_id
        float created
        string status
        string model
        int input_tokens
        int output_tokens
        float estimated_cost
        float reserved_cost
    }
```

Liên kết trên là logic. Schema SQL không khai báo foreign key cascade. Store thực hiện xóa và tách usage association trong một transaction. Cột session ID có index ở request và usage, primary keys có index do DB cấp. Schema hiện không khai báo index riêng cho `expires` và query maintenance lấy batch 100 phiên. Các quan hệ evidence/message/decision nằm trong JSON của session, không có bảng tài chính.

| Bảng | Kiểu phần quan trọng | Lý do |
| --- | --- | --- |
| `scam_sessions` | `id` UUID dưới dạng VARCHAR(36), `owner` hash SHA-256 hex VARCHAR(64), `revision` integer, Unix epoch `expires`, `state` JSON | `revision`/expiry cần điều kiện SQL và khóa theo row. JSON chứa schema phiên có thể tiến hóa qua optional/default. |
| `scam_requests` | Key `<session_id>:<request_id>` trong VARCHAR(150), session ID, fingerprint VARCHAR(64), `running/complete`, response JSON, Unix epoch created | Bền vững cho idempotency và recovery. Không cấp quyền thông qua request ID. |
| `scam_counters` | Scalar key, integer calls, float cost | Daily UTC, optional live-test lifetime, SQL rate limit scopes và `inflight-lock`. |
| `llm_usage` | Reservation ID, nullable association với phiên, thời điểm, provider model, status, token và estimated/reserved cost | Accounting từng attempt. Khi xóa phiên giữ accounting và đặt session ID null. |

Retention tính từ `Store.create` và không kéo dài do đọc cache. Snapshot của request chứa state ở thời điểm hoàn tất request đó. Replay có thể trả state lịch sử của một request thấp hơn current session revision. Khi cần gửi lượt mới sau retry/reload, client đọc state hiện hành.

### 9.2 Transaction boundaries

| Transaction | Trình tự chính | Invariant |
| --- | --- | --- |
| Create | Insert session row, owner hash, revision 0 và expiry | Bản async có task creation. Turn phải đợi creation trước claim. |
| Claim | Khóa row session còn hạn, tra replay key và fingerprint, kiểm running/revision/status, update revision và prepared JSON, insert running request | Một request ID cùng fingerprint được replay. Không tiến inference nếu claim thất bại. |
| Reserve inference | Khóa counter `inflight-lock`, fresh active usage count, kiểm phiên, charge counters và insert usage reservation | Chi phí, concurrency và reservation cùng transaction. |
| Final save | Khóa session row, chuyển đúng running request thành complete và lưu response, update phiên đúng revision | SQL snapshot và replay cùng commit. Việc chốt trước đó trong RAM không thay transaction này. |
| Lease recovery | Khóa session row, tìm running request quá lease, giữ evidence từ checkpoint, reset processing và ghi request complete với lỗi interrupted | Recovery không tự gọi lại model. Caller phải quyết định lượt kế tiếp trên revision được khôi phục. |
| Remove | Khóa session, xóa replay rows, bỏ liên kết usage, xóa session | Owner API điều phối task đang chạy trước khi xóa. Quota ledger giữ lại. |

SQL pool dùng `pool_size=3`, `max_overflow=2` theo profile. `Store.connect` dùng SQLAlchemy, psycopg và CA certifi. Với PostgreSQL, connect/statement/lock timeout được cấu hình cùng ngưỡng SQL hiện hành. Task sync SQL chạy qua `asyncio.to_thread`. `create_all` dùng để bootstrap ở non-production, chưa có framework incremental migration. Production startup đợi kiểm schema qua ready.

### 9.3 RAM registry

| Object | Nội dung | Lifecycle |
| --- | --- | --- |
| `LiveSession` | State copy, owner hash, cache expiry, retention deadline, creation task, job map, `tail`, deleting flag và estimated payload bytes | Tạo khi create async hoặc register phiên đọc từ DB. Cache hit trả deep copy. Cache access có thể gia hạn cache TTL, không gia hạn retention. |
| `TurnJob` | Fingerprint, latest draft, result envelope, persistence status và task | Submit ghi vào registry theo request ID riêng của session. Trim job cũ sau khi đã có thể phục hồi. |
| `tasks` và semaphore | Toàn bộ execution tasks và quota queue | Chặn admission vượt tổng running + queued. Chờ slot tối đa 15 giây theo profile. |

Registry kiểm duplicate request trước khi tạo job. Lượt thứ hai của cùng phiên không được vượt qua lượt trước. Khi lượt trước đã có kết quả ở RAM nhưng chưa save, lượt mới có thể được nhận theo revision hiện hành, rồi task chờ tail trước khi claim SQL. Background save giải phóng execution slot trước khi phần persistence hoàn tất nhưng task vẫn được theo dõi. Cache đẩy ra các phiên đủ điều kiện khi vượt số session hoặc ước lượng bytes. Phiên có job quan trọng chưa lưu không được coi là cache có thể bỏ tùy ý.

### 9.4 Client recovery decision tree

```mermaid
flowchart TD
    A["Client có pending request ID"] --> B["GET status_url với owner token"]
    B --> C{"Status và persistence"}
    C -->|"running"| D["Theo dõi SSE hoặc poll cùng URL"]
    C -->|"complete + saved"| E["Dùng result và đồng bộ revision"]
    C -->|"complete + pending"| F["Có thể hiển thị final, poll tới trạng thái lưu"]
    C -->|"complete + failed"| G["Báo kết quả chưa lưu, đọc lại phiên"]
    C -->|"not_found hoặc conflict"| H["GET session state trước khi gửi lượt mới"]
    C -->|"404 phiên"| I["Phiên hết hạn, đã xóa hoặc token không có quyền"]
    H --> J["Chỉ gửi lượt mới khi người dùng chọn và revision đúng"]
```

Nếu mất kết nối giữa create 202 và ghi DB, browser có thể có owner token khi hàng SQL chưa xuất hiện. Nếu force kill giữa checkpoint và final, evidence có thể tồn tại nhưng response chưa có. Khi quá lease, stale request được recover bằng state durable. Mất RAM trước checkpoint có thể mất pending work. Trong cả hai trường hợp, tham chiếu cũ không phải bằng chứng provider đã hoàn tất hoặc chưa tính phí.

### 9.5 Xóa và hết hạn

`DELETE /v1/sessions/{id}` cần owner. Registry đánh dấu deleting, chờ các task liên quan rồi xóa DB. Session đọc qua RAM hoặc SQL vẫn kiểm retention deadline. Maintenance định kỳ mỗi 60 giây và batch tối đa 100 phiên hết hạn. Browser có thể còn shortcut metadata; lúc mở lại, 404 cho phép client loại khỏi danh sách hoặc báo hết hạn. Lịch sử biên nhận no-AI ở local chỉ tồn tại trên browser, xóa từ UI không phát sinh mutation trên DB.

[Storage implementation](pipelines/scammind/storage.py) · [Interactive implementation](apps/api/interactive.py) · [SQL design](docs/database/DATABASE_SCHEMA.md)

## 10. Provider, latency, capacity và ngân sách

### 10.1 Provider protocol

Gateway tạo một `httpx.AsyncClient` dùng connection pooling, timeout riêng, HTTPS config và semaphore. Request mặc định gọi `POST /chat/completions`, chỉ gửi model, system/user messages, max tokens, JSON-object response format, thinking disabled, và streaming/usage options khi có stream. Base URL và model lấy từ Settings. `GET /models` chỉ dùng probe readiness và model existence. API key ở server.

Với streaming, Gateway tích lũy content JSON, parse delta và gửi câu đã validate qua callback. Non-stream path có retry bounded nếu upstream trả 429/5xx. Stream path không tự khởi chạy lần gọi thứ hai sau lỗi để tránh nhân đôi chi phí và output giữa chừng. Phần cuối provider có thể thiếu usage. Khi đó ledger ghi trạng thái phù hợp với mức biết được, các counter giữ dự trù bảo thủ.

### 10.2 Accounting lifecycle

| Status ở `llm_usage` | Ý nghĩa |
| --- | --- |
| `reserved` | Đã giữ ngân sách/concurrency, request có thể đang chạy hoặc chưa settle. |
| `completed` | Upstream trả usage, lưu input/output tokens và estimated cost. |
| `completed_unknown_usage` | Có output hoàn tất nhưng thiếu usage hợp lệ. |
| `failed_unknown_usage` | Timeout, bị hủy hoặc lỗi upstream chưa biết chi phí. Giữ lease/conservative reserve. |
| `rejected` | Provider reject xác định, nằm ngoài active lease sau khi cập nhật status. |

```text
reserve_estimate =
  (serialized_message_utf8_bytes * configured_input_usd_per_million
   + max_output_tokens * configured_output_usd_per_million) / 1_000_000

usage_estimate_after_response =
  (prompt_tokens * configured_input_usd_per_million
   + completion_tokens * configured_output_usd_per_million) / 1_000_000
```

Estimate trước lượt dùng byte bound chủ ý bảo thủ. Counter không hoàn lại phần chênh khi settle. Ledger dùng giá cấu hình của ứng dụng, không phải hóa đơn upstream. SQL concurrency xem các trạng thái reserved/unknown failure trong cửa sổ `turn_timeout_seconds + 15` giây. Gateway semaphore còn giới hạn in-flight trong process. `LIVE_TEST_ENABLED` là cờ tính thêm scope test lifetime, không phải công tắc bật/tắt provider runtime.

### 10.3 Profile hiện hành và ràng buộc

| Loại | Giá trị ở profile đã rà | Tác động |
| --- | --- | --- |
| Provider model | `deepseek-flash`, `ORCHESTRATION_MODE=joint` | Thường một call cho inference turn trong demo, hai trách nhiệm logic |
| Input | 64.000 ký tự cho mỗi free-text field. Full serialized provider messages cap 256 KiB UTF-8. Raw HTTP body cap 512 KiB. | Nhiều lượt tích lũy và overhead prompt có thể vượt cap model dù từng lượt hợp lệ. |
| Output | Joint 2.048 tokens theo config. Sequential có giới hạn riêng ở từng task. | Thời gian output và khả năng JSON hợp lệ thay đổi với độ dài/context. |
| Provider/turn | Provider 35 s và Turn 85 s | Provider timeout chỉ là một phần của request. |
| Endpoint/proxy/client | App deadline 110 s, Nginx read/send 120 s, browser mutation budget 125 s; SSE client có abort và polling fallback | Khi response SSE đã mở mà hết deadline, client có thể thấy ngắt stream rồi kiểm status. |
| Lease | 120 s ở SQL request | Quá lease mới recover checkpoint. |
| Admission | 6 running, 12 queued, queue wait 15 s | Backpressure thay vì mở task vô hạn. |
| Cache | 96 session RAM, 64 MiB estimated payload, TTL 300 s, hai recent results | Đây là dự toán payload, không bằng RSS. |
| API limits | Memory rate 60/phút theo visitor/session tại các điểm tương ứng, 600/phút theo IP, 20.000 keys | Scope theo worker. Counters tiền/concurrency vẫn dùng SQL. |
| Daily budget | 2.000 attempts và 5 USD estimated tối đa theo UTC | Khi hết một trần, block attempt trước outbound request. |
| Runtime resources | Native 1 worker, limit concurrency 64, backlog 128, keep-alive 5 s | Bản chất một worker hiện là ràng buộc với Mock Partner ledger, caches và rate limit. |

Config còn field `llm_max_input_tokens`. Gateway đang thực thi input cap theo serialized bytes, không dùng tokenizer để đếm đúng giới hạn theo token trước suy luận. Web payload limit, output schema limit và instruction word budget là ba kiểm soát khác nhau.

### 10.4 Latency budget có thể quan sát

```text
Text đầu tiên ≈ admission + create/claim + reserve + provider prefill/decode
                + đợi đủ câu qua safety + SSE transport

Final response ≈ các bước trên + phần JSON còn lại
                 + schema/grounding/policy + SSE truyền final

Durable snapshot ≈ final result + SQL final commit
```

Optimization đã triển khai gồm kết nối pooled, cache prompt/schema, checkpoint trong claim transaction, zero-LLM fast path, JointTurn, stream message sớm, background save/usage và static assets nén. Không dùng memory cache để thay SQL ở những đoạn owner, claim, reserve và durable save. Các số thực đo ở mục 14 chỉ đại diện mẫu đã đo.

[Provider gateway](pipelines/scammind/gateway.py) · [Settings](pipelines/scammind/config.py) · [Interactive background persistence](docs/decisions/0012-interactive-background-persistence.md) · [Joint streaming](docs/decisions/0013-joint-streaming-long-context.md)

## 11. Security, privacy và ownership

### 11.1 Trust boundary

| Dữ liệu hoặc quyền | Bên tin cậy | Cơ chế |
| --- | --- | --- |
| Browser text, optional conversation, note | Untrusted input | Schema, body/byte caps, redaction trước khi checkpoint và prompt, system instructions coi evidence là dữ liệu. |
| `partner_context` ở phiên | Integration server | Public create không nhận trusted field. Partner route ép source sau shared-key auth. Mock Partner gắn từ fixture và signed attempt. |
| Session owner | Caller có bearer token | Random token. SQL và registry giữ hash SHA-256. Owner mismatch/expiry cùng 404. |
| Visitor identity để tính rate | Server signed cookie | HttpOnly, SameSite strict, Secure với production. Cookie hỗ trợ fairness/rate, không thay owner token. |
| AI assessment | Model output chưa tin cậy cho tới validation | JSON schema, grounded spans, policy, reconciliation, safety và phân biệt draft/final. |
| Thanh toán thật | Payment partner | API ScamMind không có endpoint authorize/execute/unblock. |

### 11.2 Data classification

| Hạng | Ví dụ | Bảo quản |
| --- | --- | --- |
| Public demo | Metadata scenario, tên/mã tài khoản mẫu, UI | GET danh mục public khi Demo enabled. Giữ PII thật ngoài fixture. |
| Dữ liệu phiên | Redacted evidence, nội dung chat, context, assessments | PostgreSQL qua TLS, quyền theo owner và retention. Có thể được gửi tới DeepSeek trong lượt cần AI. |
| Browser owner credential | Token và metadata active | Browser origin/profile, không đưa vào URL. Shared profile có thể đọc history. |
| Server credential | Provider key, session signing secret, partner key, DB connection và tài khoản bootstrap | Server environment tách khỏi code/browser. Blob deploy chỉ có cấu hình runtime cần thiết. |
| Operational | Model, timestamps, duration, error category, token counts | Timeline/usage, owner hoặc operator đúng phạm vi. Không in toàn bộ prompt và credentials. |

Redactor dùng regex cho API keys dạng nhận diện được, DB URIs, labeled OTP/PIN/password, chuỗi số dài và email. Một số số tiền thuần chữ số có thể bị redact trong chat để giảm lộ dữ liệu. Transaction amount giữa các API có kiểu riêng ở ngữ cảnh có cấu trúc. Nếu user gửi bí mật dưới cách viết khác, regex có thể bỏ lọt. Consent của đối tác triển khai thật cần quy trình phù hợp. Demo UI đặt technical `consent=true` khi xin hỗ trợ, mặc định `partner_consent=false`.

### 11.3 Mối đe dọa và cơ chế giảm thiểu

| Rủi ro | Cơ chế hiện có | Giới hạn cần biết |
| --- | --- | --- |
| Truy cập nhầm phiên | Owner hash, constant-time compare, cùng 404 | Một browser profile có thể lưu nhiều owner tokens. Chưa có account auth hoặc quyền theo thiết bị. |
| Ghi lặp / gửi lại turn | Request ID, fingerprint, revision, SQL row locks | Response mất sau checkpoint cần kiểm status. Thiết kế không hứa exactly-once của một nhà cung cấp từ xa. |
| Tự chỉnh quyền ví từ browser | Fixture backend, HMAC attempt reference, binding và outcome check | Attempt ledger nằm trong worker. Đây là sign cho demo, không phải financial authorization. |
| Sai lệch do input và model | Prompt isolation, redaction, exact evidence, heuristic defense/safety, deterministic policy | Khớp literal span không xác nhận ý nghĩa. Dùng bộ kiểm riêng cho phủ định, chronology và mâu thuẫn. |
| Lạm dụng model | Body cap, request rate limit, queue cap, timeout, daily SQL budget và usage lease | IP/visitor limits đơn lẻ không thay account/tenant quota. |
| Cross-origin và asset injection | TrustedHost, CSP, Origin check trên mutation, cookie scope, no-store cho API, rendering text nodes | Swagger có CSP riêng cho dependency UI. Consent và defense vẫn cần process governance. |
| Tiếp xúc dữ liệu bên xử lý AI | Hạn chế context, redact, không gửi hidden story hoặc secret của server | Không có bằng chứng trong repo để bảo đảm mọi field được anonymize hoặc áp cam kết retention thay cho nhà cung cấp. |

[API middleware](apps/api/security.py) · [Security model](docs/security/SECURITY_MODEL.md) · [Frontend rendering](apps/web/components.js)

## 12. Vận hành native và quản lý lỗi

### 12.1 Runtime topology

```mermaid
flowchart LR
    Browser["Browser / backend đối tác"] -->|"HTTPS :443"| Nginx["Nginx + TLS"]
    Nginx -->|"HTTP loopback :8080"| Uvicorn["systemd · 1 Uvicorn worker"]
    Uvicorn --> Static["Release source + matching dist"]
    Uvicorn --> PG[("PostgreSQL TLS verify-full")]
    Uvicorn --> AI["DeepSeek HTTPS"]
    Certbot["Certbot timer"] --> Nginx
```

Public deploy theo native service, user riêng, loopback, resource caps và TLS termination. Nginx forward Host, protocol và IP đúng origin, tắt buffer/cache/gzip ở `/v1/` cho SSE. `proxy_next_upstream off` hạn chế proxy retry mutation không rõ trạng thái. API read path phục vụ cùng origin với UI. Backend đối tác dùng server-to-server.

Windows local chạy `scripts/start_product.ps1`. Launcher build frontend nếu toolchain có sẵn, sau đó khởi chạy Uvicorn native. Production
dùng một artifact `dist` đồng bộ với source được deploy qua nhánh main. Local và public từng được xác minh trỏ cùng database, vì vậy thao tác dọn dữ liệu hoặc provisioning phải xác định đúng phạm vi môi trường.

### 12.2 Release, graceful stop và schema

1. Code review theo `develop`, test khớp revision và lưu số đo theo đúng snapshot.
2. Khi người dùng yêu cầu push, release workflow của dự án đưa `develop` lên remote rồi merge sang `main`. Vận hành VPS tách với Git push.
3. Khi có yêu cầu deploy, kiểm tra source revision, lock dependencies và static artifact cùng phiên bản. Cài dependency theo lock và dùng native service.
4. Restart graceful theo service; app shutdown chờ tracked sessions/tasks và gateway accounting, sau đó close HTTP/SQL pools. Uvicorn grace 110 s, systemd timeout stop 125 s trong template.
5. Sau release, đối chiếu revision, readiness, OpenAPI, catalog schema, fast path và một smoke có giới hạn nếu được phép. Rollback cần giữ source, build và dependency lock đồng bộ. Không reset SQL để rollback app.

Production startup không tự tạo schema. Mọi schema revision tương lai cần nâng migration path, compatibility test và chiến lược rollback. Hiện state mới phát triển bằng JSON defaults/optional trong v1.

### 12.3 Failure matrix

| Tình huống | HTTP hoặc envelope có thể thấy | Hành động hiện có / kiểm tra theo design |
| --- | --- | --- |
| Input sai schema hoặc thiếu consent | 422 | Sửa input. Không tạo inference đã claim. |
| Payload vượt cap | 413 | Giảm request size. Kiểm cả header và số bytes nhận. |
| Owner không hợp lệ, phiên hết hạn hoặc đã xóa | 404 | Bỏ pointer stale, hiện thông báo phù hợp. |
| Key partner thiếu hoặc sai | 503 nếu chưa cấu hình, 401 nếu mismatch | Kiểm backend integration và secret config qua channel riêng. |
| Mất stream | Kết nối đóng, timeout hoặc HTTP lỗi | Poll GET cùng status URL, không tự lặp POST. |
| Revision/fingerprint conflict | 409 | GET state và status của request ID cũ trước khi quyết định gửi mới. |
| Attempt hết hạn hoặc không còn worker state | Entry/session trả lỗi validation, status/review/outcome có thể 409 | Mở attempt mới. Biên nhận đã lưu có thể đọc từ browser, không thực thi lại. |
| Queue đầy hoặc cache chưa có phiên nào evict được | 503 với `service_busy`, có Retry-After ở admission | Giữ input và chờ rồi thử lại khi chắc chưa có pending turn. |
| Queue wait timeout | Async result lỗi `queue_busy`, `persistence=not_started` | Bước inference chưa bắt đầu. Dùng client recovery. |
| Global budget/quota/rate | 429 ở API hoặc turn result `quota_exceeded` | Phân biệt hạn mức visitor/IP/session, concurrency và provider budget. |
| Store không khả dụng | 503 hoặc lỗi persistence report | Kiểm PostgreSQL, pool và lock. Không xác nhận rằng session durable khi còn pending/failed. |
| Provider lỗi hoặc output không đạt | Error code như `provider_timeout`, `provider_http_...`, `schema_validation`, `incomplete_output` | Hiện lỗi trung thực. Luồng hỗ trợ tùy chọn chỉ có thể kết thúc theo permission của ví. |
| Force kill giữa lượt | RAM result mất, còn SQL checkpoint hoặc stale lease tùy timing | Recovery từ durable state. Attempt mock của process cũ hết hiệu lực. |

HTTP middleware có thể trả 504 khi chưa bắt đầu response headers. Nếu response SSE đã bắt đầu, deadline có thể cắt stream và nhường client kiểm status. HTTP code chi tiết của demo route và SSE body cần đọc theo endpoint, không infer thành công từ một code 2xx.

### 12.4 Quan sát hệ thống

| Tín hiệu | Nơi đọc | Ý nghĩa |
| --- | --- | --- |
| `/health/live` | Process | Uvicorn app tiếp nhận request. |
| `/health/ready` | API | SQL schema đọc được và DeepSeek model có trong probe. Probe không sinh completion. |
| `X-Request-ID`, `Server-Timing` | HTTP headers | Correlation từng HTTP request và tổng thời gian handler, không đồng nghĩa thời gian final của async turn. |
| Session timeline | Owner-scoped API / state | Input checkpoint, stage provider, latency, output adapter, safety, recovery và turn. |
| `operational_metrics` | Session | Questions, logical/model attempts và strategy. |
| SQL usage/counters | Backend/operator | Attempts, reserved/settled/unknown cost và charge constraints. |
| Native logs | systemd/Nginx | Khởi động, restart, proxy/timeout. Quy trình hiện hạn chế access logs và không dump request body. |

Observability hiện đủ cho smoke và chẩn đoán theo phiên. Chưa có centralized distributed tracing, production dashboards hoặc SLO đã đo đủ. [Native deployment](docs/deployment/NATIVE_DEPLOYMENT.md) · [Release workflow](docs/deployment/GIT_RELEASE_WORKFLOW.md) · [Runtime templates](infra/scammind.service)

## 13. Hợp đồng tích hợp B2B2C

### 13.1 Khi có đối tác thật

| Mock Partner làm trong demo | Tích hợp thật thay bằng gì |
| --- | --- |
| Trả danh sách người nhận, nhãn, số dư và dữ liệu fixture | App đối tác dùng dữ liệu giao dịch và recipient intelligence của chính họ. |
| Xác định trạng thái ban đầu và nhánh rà soát | Backend đối tác chạy risk controls, chuyển snapshot rút gọn vào `/v1/partner/entry`. |
| Tạo phiên Sandbox từ attempt đã ký | Backend đối tác gọi `/v1/partner/sessions` sau consent nếu cần hỗ trợ. |
| Phone Simulator hiển thị advisory và nhận câu trả lời | App đối tác hiển thị câu hỏi và hướng dẫn do Core cung cấp. Backend chuyển lượt tới session API. |
| Mock kết quả rà soát, giữ/chặn và chuyển tiền | Đối tác tiếp tục workflow xác thực, review và payment execution của họ. |

```mermaid
sequenceDiagram
    participant P as Payment partner backend
    participant S as ScamMind API
    participant C as Core
    participant U as User in partner app
    U->>P: Initiate or review a payment
    P->>P: Read partner risk and payment control
    P->>S: POST partner entry with backend key
    S-->>P: EntryResult, no LLM
    alt Contextual help is appropriate
        P->>U: Present consent and assistance in partner UX
        P->>S: Create partner session with consent
        S-->>P: Session ID and owner token
        P->>S: Submit user context with revision/request_id
        S->>C: Process one advisory turn
        C-->>S: Structured decision and defense
        S-->>P: Final result or SSE
        P-->>U: Ask adaptive question or show verification
    else Fast path or partner-only control
        P-->>U: Continue partner flow under its own rules
    end
    P->>P: Apply partner controls before any payment operation
```

Đối tác có thể kiểm reusability bằng cách dùng `DEMO_ENABLED=false` ở môi trường riêng. Cờ này bỏ nhóm demo API và không tạo Mock Partner. UI Sandbox khi thiếu demo routes sẽ gặp trạng thái không tải danh mục. Personal và Partner Core còn độc lập.

### 13.2 Ví dụ request partner entry

```http
POST /v1/partner/entry
Content-Type: application/json
X-Partner-Key: <server-side-partner-key>

{
  "language": "vi",
  "transaction": {"amount": 85000, "currency": "VND", "recipient_status": "unknown"},
  "partner_context": {
    "source": "authenticated_partner",
    "reference": "partner-transaction-example",
    "payment_status": "warning",
    "mandatory_control": "verify_with_partner",
    "screening_requested": false
  }
}
```

Ví dụ dùng contract hiện tại dạng `allowed/warning/blocked`. Endpoint ép lại `source` ở server. Response từ rule hiện tại cho tổ hợp warning/mandatory có `status=AI_INTERVENTION_REQUIRED`, `requires_ai=true`, `partner_payment_status=warning`, `can_skip=false`, `reason=preserve_partner_controls` và `source=deterministic_entry_policy`. Ví vẫn có quyền quyết định bước tiếp theo của payment.

```http
POST /v1/partner/sessions
Content-Type: application/json
X-Partner-Key: <server-side-partner-key>
Prefer: respond-async

{
  "mode": "partner",
  "trigger": "risk_triggered",
  "consent": true,
  "partner_consent": false,
  "transaction": {"amount": 85000, "currency": "VND"},
  "partner_context": {
    "source": "authenticated_partner",
    "reference": "partner-transaction-example",
    "payment_status": "warning",
    "mandatory_control": "verify_with_partner"
  }
}
```

Sau tạo session, lưu owner token ở backend. Gửi từng lượt qua session API và dùng cùng request ID để truy vấn trạng thái của thao tác bị gián đoạn. Cờ partner consent chỉ thay đổi phạm vi structured intelligence được trả về. Consent không cấp quyền authorize giao dịch. Tại code hiện tại, session endpoint chưa yêu cầu có một receipt từ partner entry nên backend tích hợp phải giữ flow nhất quán.

### 13.3 Độ tương thích và giới hạn

| Vấn đề | Hiện trạng | Tác động |
| --- | --- | --- |
| Ngữ nghĩa status | Demo có bốn trạng thái payment độc lập. Core partner contract gộp hold/review thành warning và có mặc định allowed ở schema. | Cần định nghĩa explicit mapping và handling của missing/unknown trước pilot. |
| Cập nhật quyền trong phiên đang mở | Session giữ snapshot ban đầu. Mock attempt có current status riêng. Partner API chưa có structured events cập nhật. | Hỏi thêm sau một thay đổi có thể dùng context bảo mật cũ. |
| Identity | Một shared partner key, owner token riêng mỗi phiên | Chưa tenant isolation hoặc delegated user access. |
| Validation of consent | Boolean bắt buộc để tạo phiên | Chưa có versioned consent record, evidence của consent hoặc quy trình revoke riêng. |
| Partner observability | Public payload có decision/defense, timeline owner-scoped | Chưa có partner callback, webhook, per-tenant usage/SLA hoặc bulk provisioning. |
| Chứng minh phiên hoạt động | Smoke thật qua Demo→Core và báo cáo partner API trước đó | Chưa chạy cùng tài khoản/dữ liệu/policies production của một đối tác thật. |

[Partner routes](apps/api/main.py) · [Public contract](docs/api/API_CONTRACT.md) · [ADR ranh giới tích hợp](docs/decisions/0015-cognitive-defense-partner-boundary.md)

## 14. Kiểm chứng, research lineage và nghiệm thu

### 14.1 Bằng chứng thực tế có sẵn

| Kiểm chứng | Source version và kết quả | Giới hạn |
| --- | --- | --- |
| Native local, flow phí nhận việc qua Simulator API | Audit trước đã thấy quick screen, handoff AI, 202, DeepSeek `deepseek-flash` thật, SSE, final và SQL saved. | Một synthetic input, không dùng để đo accuracy hoặc hiệu quả chống lừa đảo. |
| Latency của lượt đó | **5,712 s** tới first text, **11,438 s** tới final ở client. Joint stage **8,484 s**, provider **6,750 s**, reserve khoảng **1,703 s**. | Đo bắt đầu trước POST message trên local. Không phải số p95, SLO hoặc kết quả VPS mới. |
| Chi phí và persistence của lượt đó | **1 attempt**, 3.626 input tokens, 1.409 output tokens, 0,0027786 USD estimated. Revision 1 durable. Xóa phiên smoke bằng owner API và giữ accounting. | Giá cấu hình, không bằng invoice. |
| Public snapshot | Audit đã xác nhận readiness HTTP 200, 9 fixture và partner entry. Đợt deploy trước có real SQL/DeepSeek/SSE public smoke. | Revision phía public cũ hơn source local. |
| QA frontend local | Quan sát ở nhiều viewport, UX mobile, lịch sử tách riêng, JSON legacy không hiện thô, fast-path receipt có thể mở lại. | Browser fixture được dùng ở một số test, không đại diện assessment bằng AI thật. |
| Targeted suite | 39/40 sau đồng bộ test call sites, source lint và format đạt theo audit. | Còn bất đồng kỳ vọng test mandatory warning và Policy v2. Không suy ra toàn bộ suite xanh. |

Test còn đỏ tên `test_joint_turn_uses_one_call_and_keeps_mandatory_policy`. Test muốn `PAUSE_AND_VERIFY` khi chỉ có `mandatory_warning`. Policy hiện trả `RECOMMEND_VERIFICATION` và risk `unknown` nếu thiếu tín hiệu grounded đủ mạnh. SSE có thể thêm lời nhắc tạm dừng vì có mandatory warning. Cần quyết định rõ ý nghĩa của warning thuần theo đối tác, và UX draft/final muốn nhất quán ở mức nào.

[System audit và kết quả](SCAMMIND_SYSTEM_AUDIT.md) · [Báo cáo deploy](docs/validation/VPS_DEPLOYMENT_2026-11-30.md) · [Transaction audit](docs/validation/TRANSACTION_FLOW_AUDIT.md)

### 14.2 Research lineage

| Nguồn | Dấu vết trong product design | Phạm vi diễn giải |
| --- | --- | --- |
| CASE | Tách responsibilities hội thoại và structured intelligence/extraction | Product JointTurn là adaptation. Offline CASE package chạy riêng. |
| SCRIPTMIND | Crime script hypothesis, cognitive questions, chính sách tạm dừng | Prompt-level concepts, chưa dùng model/weights của paper. |
| PreScam | Early progression và trạng thái insufficient evidence | Giả thuyết định tính, chưa có xác suất calibrated hoặc benchmark equivalent. |
| Multi-Level Alignment | Đề xuất phản tư và chú ý cách ngôn ngữ/hoàn cảnh ảnh hưởng quyết định | Qualitative guidance. Bốn phép alignment của paper nằm trong research. |
| Combating APP Scams | Intervene trước điểm gửi tiền và gợi ý independent verification | Product interventions và phân vai ví. |
| FraudRecon | Tách taxonomy/signals/evidence và task decomposition | Design reference, không có pipeline tạo dữ liệu runtime. |

Product adaptation có provenance `EXTENSION`. Kết quả tái lập, chất lượng đối thoại và effectiveness chưa được chứng minh bởi một smoke. Research artifacts được quản lý theo registry, dependency rules và evaluation policy riêng. [Integration matrix](docs/research/RESEARCH_INTEGRATION_MATRIX.md) · [Registry](research/registry.yaml)

### 14.3 Acceptance matrix để review một thay đổi

| Check | Input và điều kiện | Outcome mong đợi |
| --- | --- | --- |
| AC-01 Fast path | Fixture `legitimate`, dữ liệu nguyên vẹn, không yêu cầu hỗ trợ | Không có AI session/provider attempt; Mock Partner trả receipt. |
| AC-02 Sàng lọc | Fixture preventive, chọn mục đích routine đủ điều kiện | Fast path. Với text về rủi ro còn thiếu, chuyển sang Core và giữ input người dùng. |
| AC-03 Hai bề mặt dùng cùng Engine | Một Personal session và một Sandbox session đã yêu cầu model | Cùng `Engine.turn`, schema, policy và transport. Khác trusted partner context. |
| AC-04 Hard block | Blocked fixture, người dùng mở AI và trả lời đầy đủ | Partner status vẫn blocked. Outcome completion không thành công. |
| AC-05 Tạm giữ | Held fixture, trước/sau `partner_review` | Trước review không complete. Sau review allowed phải có xác nhận riêng, cộng điều kiện advisory nếu đã khởi tạo. |
| AC-06 No fake grounding | Model trả evidence reference thiếu hoặc quote không khớp | Lượt fail hoặc optional hypothesis bị quarantine theo schema. Không lưu như fact hợp lệ. |
| AC-07 Retry và replay | Gửi cùng request ID với payload giống/khác, trải qua mất kết nối | Payload giống lấy result phù hợp nếu có; payload khác conflict. Không mở provider call mới cho replay. |
| AC-08 SQL interruption | Force failure khi pending final save trong test cô lập | UI phân biệt final đã thấy với durable chưa xác nhận. Recovery không tự gọi inference lại. |
| AC-09 Owner và retention | Token sai, đúng, phiên expired và owner delete | Chỉ owner đúng đọc/xóa. Sau xóa snapshot và replay biến mất; accounting không reset. |
| AC-10 Separation | `DEMO_ENABLED=false` | Core, Personal và Partner API giữ khả năng composition. Nhóm demo không đăng ký. |
| AC-11 Dữ liệu riêng | Mở lịch sử Personal và Simulator, đổi locale, mở một receipt legacy | Hai lịch sử tách. Receipt copy đúng, JSON technical không che thông tin cần đọc. |
| AC-12 Runtime evidence | Một bounded synthetic turn đã được phép, kiểm ledger và status | Trace thống nhất từ 202 → model → SSE → SQL saved. Có cleanup mục test riêng. |

Đánh giá chất lượng cần xem riêng tỷ lệ câu hỏi có giá trị, đủ bằng chứng khi kết luận, hướng dẫn xác minh cụ thể, tránh ma sát cho giao dịch lành tính, thái độ tôn trọng, UI latency và hành vi khi từ chối chia sẻ. Các metric trong nghiên cứu phải gắn dataset, protocol và provenance. [Thiết kế đánh giá phòng vệ nhận thức](docs/research/COGNITIVE_DEFENSE_EVALUATION.md)

## 15. Các quyết định còn mở và thiết kế đề xuất

Mục này tập trung vào bước mở rộng từ một native demo sang pilot B2B2C. Các mục dưới là **đề xuất**, chưa xuất hiện trong runtime được mô tả ở trên.

### 15.1 Đề xuất · Hợp nhất payment-control contract

Tạo phiên bản partner DTO có status rõ ràng, nhận đầy đủ `allowed/review_required/temporarily_held/blocked/unknown` và phân riêng receiver/transaction signals. Mỗi snapshot có `partner_reference`, `observed_at`, `control_version` cùng flags cho phép gọi hỗ trợ. Missing control status phải được biểu diễn explicit. Adapter mapping mới sẽ giữ Core nhận advisory context mà không phải sao chép permission logic của đối tác.

Tiêu chí chốt gồm cùng input qua Demo Adapter và Partner Adapter phải giữ cùng nghĩa, partner hold không bị suy diễn thành allowed, stale update bị từ chối theo version và downgrade risk không làm đổi quyền. Cần lên việc migration từ partner DTO hiện tại, định nghĩa client compatibility và triển khai lần lượt theo ADR.

### 15.2 Đề xuất · Tenant boundary và consent

Bổ sung tenant-scoped credential lifecycle, gắn session với tenant/principal, phân quyền truy cập structured intelligence, audit consent/version và retention. Quyền truy xuất callback hoặc report phải độc lập với quyền gửi hội thoại. Lộ key của một tenant cần có khả năng revoke độc lập. Dữ liệu tenant khác phải bị từ chối qua mọi GET/POST/DELETE, kể cả replay và SSE.

### 15.3 Đề xuất · Evidence lifecycle và policy quality

Định nghĩa taxonomy tín hiệu ổn định hơn, contract cho polarity/source, và nhóm evidence theo incident để tránh phối dữ kiện từ nhiều khoản chuyển khác nhau. Tách claim về sự kiện khỏi claim về thao túng. Đưa các trường hợp có phủ định, chỉ giao dịch với người quen, lời kể gián tiếp, đổi bối cảnh và cảnh báo chỉ từ ví vào regression set. Giữ verdict bảo vệ ở policy thay vì mở thêm inference không cần thiết.

Thiết kế UX cho `mandatory_warning` cần chốt hành vi SSE và final trước khi cập nhật test. Nên tách “yêu cầu ví kiểm tra” với “dấu hiệu grounded trong nội dung người dùng”, đồng thời có text cho trường hợp cả hai cùng tồn tại.

### 15.4 Đề xuất · Durability và khả năng mở rộng

Trước khi chạy nhiều worker, cần quyết định backend nào là owner của ephemeral task, status stream và budget admission. Có thể giữ monolith và thay phần coordination nếu một worker không còn đủ. Đánh giá một durable claim/task protocol có restart recovery, status lease và retention theo thiết kế hiện có. Mock payment attempt hiện là dữ liệu demo, cân nhắc tách nó khỏi yêu cầu mở rộng nếu bản demo vẫn chạy một worker.

Điều kiện nghiệm thu gồm restart trong lúc queue/stream/save, duplicate idempotency across workers, quota không vượt khi contention và lệch trạng thái không khiến partner control bị mở. Capacity test cần có baseline đọc SQL, time-to-first-text, provider latency, final save và tỷ lệ queue rejection. Không đặt SLO trước số đo có đại diện.

### 15.5 Đề xuất · Release và vận hành quan sát được

Đưa revision/build ID công khai tối thiểu vào health metadata hoặc deployment manifest để nhận biết lệch UI/API. Thiết lập cảnh báo theo lỗi readiness, provider timeout, output validation, persistence failed, 429 và SQL contention. Chuẩn hóa backup/restore drill trước pilot và tiếp tục quy trình deploy chỉ khi được yêu cầu.

## 16. Bản đồ source, checklist và thuật ngữ

### 16.1 Tìm đúng nơi sửa

| Nhu cầu | File vào trước | Các bất biến cần kiểm |
| --- | --- | --- |
| Đổi lời thoại hoặc câu hỏi tiếp theo | [Joint prompt](pipelines/scammind/prompts/joint.md), [Reconcile](pipelines/scammind/interventions.py) | One material question, grounding, phù hợp policy, không hứa safety. |
| Đổi safety hoặc evidence validation | [Engine](pipelines/scammind/engine.py), [Safety](pipelines/scammind/safety.py), [Schemas](pipelines/scammind/schemas.py) | Exact spans, redaction trước persist, draft/final, failure envelope. |
| Đổi mức rủi ro/nhánh khuyến nghị | [Policy](pipelines/scammind/policy.py), [Entry](pipelines/scammind/entry.py) | Ranh giới partner, context không đồng nghĩa risk, mandatory rule và test. |
| Đổi kịch bản ví hoặc outcome | [Catalog](apps/api/mock_partner_scenarios.json), [Adapter](apps/api/mock_partner.py), [Simulator](apps/web/simulator.js) | Amount/fee, binding, hold/block, same action replay, no-LLM paths. |
| Đổi frontend chat và lịch sử | [App](apps/web/app.js), [Assessment](apps/web/assessment.js), [API client](apps/web/api-client.js) | Owner token, pending recovery, locale, separate histories và text-only render. |
| Đổi protocol public API | [FastAPI](apps/api/main.py), [API contract](docs/api/API_CONTRACT.md) | Backward compatibility, OpenAPI, auth, serialization của partner scope. |
| Đổi queue hay timing | [Interactive](apps/api/interactive.py), [Store](pipelines/scammind/storage.py), [Settings](pipelines/scammind/config.py) | Claim/save ordering, cache expiry, SQL locks, request lease và quota. |
| Đổi provider/model | [Gateway](pipelines/scammind/gateway.py), [Shared protocol](packages/llm_providers/src/scammind_llm_providers/protocol.py) | LLMProvider contract, one-call path, usage semantics, timeouts và JSON output. |
| Đổi triển khai | [systemd](infra/scammind.service), [Nginx](infra/scammind.nginx.conf), [Runbook](docs/deployment/NATIVE_DEPLOYMENT.md) | Native topology, one worker trước khi có shared coordination, TLS, same-origin SSE. |
| Thêm research method | [Registry](research/registry.yaml), [Integration rules](docs/architecture/DEPENDENCY_RULES.md) | Research isolation, provenance, evaluation và promotion gate. |

### 16.2 Checklist review

1. Xác định revision, môi trường, peer modules và nguồn sự thật của dữ liệu.
2. Viết rõ thành phần đang thay đổi và bất biến phải giữ ở mục 1.4.
3. Đọc cả fast path lẫn path có AI. Kiểm receive, processing, final, durable và fallback.
4. So sánh code, contract, client call sites và tài liệu. Kiểm test có đúng với policy mong muốn.
5. Test hẹp theo thay đổi. Chỉ dùng inference thật trong scoped smoke khi được phép. Lưu số liệu theo đúng revision.
6. Với deployment, giữ source, build và schema tương thích. Phân biệt làm mới local với release public.

### 16.3 Thuật ngữ

| Từ | Nghĩa trong dự án |
| --- | --- |
| Fast Path | Quy tắc entry/confirmation không cần model và không mở phiên AI. |
| JointTurn | Một structured model response chứa Intelligence và Defense. Hai vai trò cùng một inference. |
| Grounding | Gắn nhận định với evidence ID và span nguồn cụ thể đã qua redaction. |
| Cognitive defense | Hỏi và gợi mở để người dùng nhận diện điều đang tác động đến quyết định rồi kiểm chứng độc lập. |
| Attempt | Một lần mô phỏng chuyển tiền. Có token tham chiếu và state do Mock Partner giữ. |
| Session | Một cuộc phòng vệ nhận thức có owner, revision và bối cảnh tích lũy. |
| Request receipt | Request ID/status URL của một lượt AI hoặc ghi outcome. Khác attempt token và owner token. |
| Draft | Phần message đang stream đã qua safety trước khi hoàn tất toàn bộ validation. |
| Terminal advisory | Khuyến nghị đã đủ cho lượt hiện tại. Phiên vẫn có thể active. |
| Checkpoint | Snapshot đầu vào được claim trong SQL trước khi gọi provider. |
| Durable | Trạng thái đã có commit bền vững trong SQL. |
| Synthetic | Dữ liệu hoặc kết quả tạo cho demo. Khi áp dụng ở payment/recipient, provider AI và lưu trữ phiên vẫn là runtime thật. |
