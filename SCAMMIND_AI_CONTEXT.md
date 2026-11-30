# ScamMind — Tổng hợp sản phẩm, giao diện, kiến trúc và demo cho AI

> Snapshot ngày **30/11/2026**, nhánh **develop**, source baseline **22ac79b**.
> Đây là tài liệu context có thể gửi độc lập cho AI khác. Nội dung mô tả implementation
> hiện tại; phần chưa xác minh được ghi riêng. Tài liệu không chứa API key, mật khẩu,
> connection string thật hoặc dữ liệu hội thoại của người dùng.

## 1. ScamMind là gì?

ScamMind hỗ trợ người dùng xem xét **yêu cầu chuyển tiền đáng ngờ**, làm rõ hoàn cảnh và
chọn cách xác minh trước khi quyết định. Hệ thống chú ý cả thông tin thanh toán lẫn bối
cảnh bên ngoài ứng dụng: tin nhắn tuyển dụng, giả danh, thúc ép chuyển gấp, yêu cầu giữ bí mật…

Hai cách sử dụng chính:

1. **Trợ lý AI:** người dùng kể sự việc hoặc dán hội thoại, nhận câu hỏi và hướng dẫn xác minh.
2. **Mô phỏng giao dịch:** người xem thao tác trong ví demo, rồi trải nghiệm can thiệp của ScamMind.

Đây là công cụ hỗ trợ đánh giá và xác minh. Product không tự xác thực danh tính người nhận,
không tra cứu tài khoản ngân hàng thật và không thực hiện chuyển tiền. Khuyến nghị không
phải bảo đảm một giao dịch an toàn hay kết luận điều tra.

Repository: https://github.com/trander-25/ScamMind — phát triển trên `develop`.
`main` là snapshot trước đó; không coi hai nhánh có cùng trạng thái.

## 2. Trạng thái hiện tại và các URL

| Thành phần | Trạng thái cần hiểu đúng |
| --- | --- |
| Source UI/API/Engine | Đã implement; frontend HTML/CSS/JS, backend Python/FastAPI |
| AI ở runtime đầy đủ | DeepSeek API thật, không dùng FakeLLMProvider làm product mặc định |
| Lưu trữ runtime đầy đủ | PostgreSQL thật; cấu hình TiDB Cloud với PostgreSQL compatibility |
| Ví và kịch bản demo | Dữ liệu giao dịch/người nhận/số dư tổng hợp, không tiền thật |
| Full application local | Chạy native qua `scripts/start_product.ps1`, mặc định cổng `8080` |
| Visual preview | Lượt chỉnh UI gần nhất dùng static-only preview cổng `18183`, không có backend API |
| Backend connectivity gần nhất được ghi nhận | Startup từng thất bại vì PostgreSQL connection timeout; chưa xác minh lại trong lượt tổng hợp này |
| Production hosting | Chưa có public host/domain/TLS/service/backup được xác minh trên VPS thật |

**Không nhầm preview với hệ thống đầy đủ:** `http://127.0.0.1:18183/` chỉ phục vụ build
để xem giao diện. Nó không cung cấp câu trả lời AI giả và không chứng minh chat/API/database
đang hoạt động. `http://127.0.0.1:8080/` là địa chỉ mặc định khi native backend khởi động được.
Các địa chỉ local phụ thuộc process đang chạy, không phải URL public cố định.

## 3. Navigation và nội dung bốn tab

| Tab tiếng Việt / English | Route | Vai trò |
| --- | --- | --- |
| Trang chủ / Home | `/` | Giải thích sản phẩm và dẫn vào hai cách trải nghiệm |
| Trợ lý AI / AI assistant | `/protect` | Hội thoại tự do, lịch sử phiên, đánh giá và bằng chứng |
| Mô phỏng giao dịch / Transaction simulator | `/sandbox` | Ví demo, chọn kịch bản và tương tác với API thật khi gửi |
| Tích hợp / Developers | `/developers` | Hướng dẫn ngân hàng/ví gọi API và sử dụng kết quả |

Cả bốn route được FastAPI phục vụ cùng một HTML. JavaScript điều khiển view, navigation
và i18n; reload/deep link vẫn được hỗ trợ. Navbar cố định, giữ cùng vị trí giữa các tab.
Tiếng Việt/Anh được chọn qua nút ngôn ngữ và lưu theo hồ sơ trình duyệt.

### 3.1. Trang chủ

Các phần theo thứ tự:

1. Hero: **“Bảo vệ quyết định, không chỉ giao dịch.”**; giới thiệu tình huống đáng ngờ,
   nút vào mô phỏng và trợ lý AI; artwork hội thoại và background ribbon riêng.
2. **“Điều gì dẫn tới một lần chuyển tiền?”**: thông tin bên ngoài ứng dụng → thao tác
   thanh toán trong ứng dụng → ScamMind hỏi phần còn thiếu và hướng dẫn xác minh.
3. **“Hiểu nhiều hơn. Hỏi ít hơn. Bảo vệ tốt hơn.”**: ba thẻ Limited/Partial/Full Context,
   dẫn tới `/sandbox?scenario=cold|partial|full`.
4. **“Mỗi thông tin mới giúp làm rõ quyết định”**: Phân tích → Can thiệp nhận thức →
   Tự nguyện bổ sung → Phân tích lại. Đây là cách giải thích trải nghiệm, không bốn model calls.
5. **“Bắt đầu từ điều bạn cần.”**: hai thẻ CTA cho mô phỏng giao dịch và trợ lý AI.
6. Footer: ScamMind, thông tin dự án/sự kiện và liên kết API docs.

Đã bỏ chapter **“Từ nghiên cứu đến trải nghiệm phòng vệ”**, danh sách paper và link đi kèm.
Trang chủ không hiển thị benchmark hoặc tuyên bố đã reproduce hiệu năng nghiên cứu.

### 3.2. Trợ lý AI

- Một ô chat duy nhất. Người dùng có thể kể sự việc dài, số tiền, hoàn cảnh hoặc dán hội thoại.
- Empty state có bốn gợi ý khởi đầu tĩnh: chuẩn bị chuyển tiền, kiểm tra hội thoại,
  lời mời làm việc đáng ngờ, nghi ngờ bị lừa. Bấm gợi ý này **điền ô nhập**, chưa gọi AI.
- **Enter gửi**, Shift+Enter xuống dòng; Enter trong lúc bộ gõ IME ghép chữ không gửi nhầm.
- Khi gửi, tin nhắn và mục lịch sử tạm hiện ngay; session/task được tạo bất đồng bộ.
- Nhận text qua authenticated SSE; bubble được cập nhật khi model đang trả lời.
- Kết quả có thể gồm câu hỏi, nhận định có giới hạn, checklist xác minh và gợi ý hỏi tiếp.
- Các gợi ý sau câu trả lời ưu tiên `suggested_questions` do model sinh cùng lượt;
  fallback đọc `quick_replies`. Bấm những gợi ý này gửi lượt tiếp theo.
- Hiển thị paragraph/bullet/**emphasis** bằng DOM text nodes; không render HTML từ model.
- Desktop: history trái, chat giữa, assessment phải. Tablet: assessment xuống dưới chat.
  Mobile: history mở thành drawer.
- Nút **Phân tích** mở hai tab **Đánh giá** và **Bằng chứng**. Task timeline không còn trong UI.
- Phiên có kết luận giao dịch vẫn có thể chat tiếp. End/decline/turn cap mới đóng session.
- Có tạo phiên mới, mở lại lịch sử và xóa phiên. Error giữ nội dung và hướng xử lý cụ thể.

Đã bỏ entry **Ghi lại sự việc**, **Lịch sử và dữ liệu**, vùng nhập giao dịch/hội thoại riêng,
đoạn hướng dẫn phím tắt và đoạn consent dài trên giao diện. Legacy report URL và `/outcome`
vẫn giữ tương thích; chúng không phải một tab demo mới.

API vẫn yêu cầu `consent=true`; frontend hiện truyền cờ này theo flow tạo phiên. Sandbox còn
truyền `partner_consent=true`. Không suy diễn các cờ API thành một hệ thống quản lý consent
production đã được kiểm chứng đầy đủ.

### 3.3. Mô phỏng giao dịch

Trang có một bộ chọn kịch bản, nút **Làm lại**, điện thoại demo, tình huống và assessment.
Không cần mã truy cập; không có dialog Cấu hình, Intelligence Monitor hoặc raw API state.

PhoneFrame tự tính chiều cao còn lại sau navbar và toolbar; toolbar được đo bằng ResizeObserver.
Khung điện thoại co theo viewport, phần nội dung dài cuộn **bên trong**. Desktop phone sticky
khi đọc cột bên cạnh; mobile ưu tiên phone, tình huống/assessment nằm sau. Màn hình cực thấp
cần cuộn nội dung phone, không phải mọi form đều thấy đầy đủ cùng lúc.

Flow thông thường:

```text
Chọn kịch bản → Trang chủ ví → Chuyển tiền → Chọn người nhận → Nhập giao dịch
→ Xác nhận/kiểm tra → AI xử lý → Hỏi thêm hoặc đưa hướng dẫn
→ Có thể chia sẻ bằng chứng text → Phân tích lại
→ Xem khuyến nghị → Tạm hoãn / Hủy / Tiếp tục theo policy ví demo
```

Các phase của UI: `WALLET_HOME`, `SELECT_RECIPIENT`, `TRANSFER_FORM`, `TRANSFER_REVIEW`,
`AI_PROCESSING`, `COGNITIVE_INTERVENTION`, `EVIDENCE_UPLOAD`, `DECISION`, `TRANSFER_OUTCOME`,
`ERROR`, `RATE_LIMITED`.

**Bảy fixture đầu vào** trong `apps/web/simulator-scenarios.js`:

| ID / Tên | Giao dịch mặc định | Mục tiêu trải nghiệm |
| --- | --- | --- |
| `cold` / Kẻ lừa đảo chưa được biết đến | 3.000.000 VND, người nhận mới, purpose/hội thoại trống, trigger preventive | Hệ thống cần hỏi hoàn cảnh trước khi biết câu chuyện tuyển dụng |
| `partial` / Chỉ có một phần hội thoại | 2.500.000 VND, đoạn yêu cầu chuyển trước | Bổ sung danh tính/mục đích còn thiếu |
| `full` / Có đầy đủ hội thoại | 3.000.000 VND, phí nhận việc, câu chuyện có thúc ép/bí mật | Phân tích bằng chứng đã cung cấp, nếu cho phép chia sẻ |
| `risk` / Giao dịch bất thường | 15.000.000 VND, behavioral anomaly và mandatory warning | Thêm bối cảnh bên ngoài vào cảnh báo có sẵn của ví demo |
| `legitimate` / Giao dịch hợp lệ | 1.800.000 VND, cửa hàng quen, hàng/hóa đơn đã đối chiếu | Xem xét giải thích hợp lý, không mặc định mọi yêu cầu thanh toán là scam |
| `insufficient` / Người dùng không muốn chia sẻ | 2.000.000 VND, còn ít bối cảnh | Từ chối chia sẻ và kết thúc có giới hạn |
| `custom` / Tùy chỉnh kịch bản | 1.000.000 VND, cờ mặc định fixture | Nhập amount/purpose trong phone, bổ sung text khi chia sẻ; không có advanced settings |

Tên kịch bản không phải ground-truth verdict bị gắn sẵn vào model. `initialContext` mô tả
mục tiêu dữ liệu của fixture; context thực tế do Engine suy ra từ dữ liệu thật đã gửi.

- Số dư 25 triệu, người nhận, phí và thao tác chuyển tiền là **simulation**.
- Câu chuyện và gợi ý nhập vai là **synthetic input**, không dataset thật của ngân hàng/Google.
- Gợi ý trả lời hoặc **Điền bằng chứng mẫu** chỉ điền text; gửi/phân tích mới gọi API.
- Hội thoại fixture chỉ gửi khi flow chia sẻ cho phép; câu chuyện tuyển dụng của cold chưa
  được đưa hết vào lượt đầu.
- Đổi kịch bản/Làm lại chỉ reset state UI, không tự gọi model; phiên cũ vẫn ở lịch sử.
- Reload/mở lại phiên dùng GET để lấy state/task; không tự tạo lại paid inference.
- Khi action là `PAUSE_AND_VERIFY`, policy ví demo không cho tiếp tục giao dịch.
  Đây là policy local của ví demo, không lệnh chặn tiền tại ngân hàng thật.

### 3.4. Tích hợp / Developers

Trang này là hướng dẫn thực hành, gồm:

1. Vị trí ScamMind trong flow ngân hàng/ví: risk checks hiện có → hỏi ngữ cảnh → hướng
   dẫn người dùng xác minh → ứng dụng đối tác quyết định bước thanh toán.
2. Tạo session bằng `POST /v1/sessions`, gửi transaction/trigger/consent.
3. Gửi lời người dùng bằng `/messages`, kèm revision và request_id.
4. Nhận SSE text/done; khôi phục request cũ khi mất kết nối.
5. Mapping decision actions và xử lý 409/429/503/504 hoặc lỗi job.
6. cURL có nút copy, liên kết `/docs` và `/openapi.json`.

Các snippet không tự thực thi. API minh họa partner flow hiện dùng mode `sandbox`; không
coi trang Developers là SDK/connector ngân hàng, SSO partner hoặc webhook đã triển khai.

## 4. Design system và bản sắc giao diện

| Thuộc tính | Implementation hiện tại |
| --- | --- |
| Palette | Primary `#d42a87`, brand text `#a50064`, blush `#fef1f9`, ink `#2a0a1d`, muted `#6b5d66`, nền mận đậm |
| Body/controls | Be Vietnam Pro400/600/700, tự host Latin/Vietnamese WOFF2 |
| Display | Nunito700, tự host |
| Chữ nhấn | Lora600 italic ở hai heading Landing, tự host, SIL OFL kèm repo |
| Hình dạng | Controls khoảng10px radius, cards/panels20px, phone có token hình học riêng |
| Hero | Tối thiểu một viewport trừ navbar; typography/ảnh co theo cả chiều rộng/cao |
| Artwork | `conversation-glass.webp` và `hero-ribbon.webp` tạo riêng cho ScamMind |
| Hover | Tint/viền/ánh sáng, icon/CTA dịch nhẹ; hitbox card giữ nguyên |
| Scroll reveal | Opacity750ms, transform900ms, delay nhóm70/140ms, xuất hiện một lần |
| Ambient | Background18s và artwork float7s, dừng khi không được xem |
| Pointer motif | Checkbox/link nodes nhỏ, pool tối đa8, fade900ms, spacing32px/110ms |

Pointer motif chỉ trang trí `aria-hidden`, không biểu thị AI đã kiểm tra hay xác minh dữ liệu.
Không phát trên copy/CTA, touch hoặc reduced-motion. Không có nút Tắt hiệu ứng; hiệu ứng tự
bật khi phù hợp visibility, vẫn tôn trọng `prefers-reduced-motion` của hệ điều hành.

Ảnh quét/HTML MoMo chỉ là tham chiếu màu, nhịp chapter và hierarchy. Không đóng gói proprietary
fonts, logo/sponsor, nhân vật, rocket/dice hoặc screenshot làm UI. Typography/geometry và
artwork của ScamMind được quản lý riêng. Tài nguyên nguồn giữ ngoài web root/repo.

## 5. Kiến trúc hệ thống tổng thể

Product hiện là **API-first monolith**, chạy native, một Uvicorn worker. Không microservices,
Redis/Celery, vector database hoặc model chạy local. Frontend và API cùng origin.

```mermaid
flowchart TD
    Browser[Browser: bốn route, history, SSE] --> API[FastAPI: ownership, validation, limits]
    API --> Interactive[InteractiveSessions: cache, admission, tracked tasks]
    Interactive --> Engine[ScamMind Engine]
    Engine --> Guards[SQL claim, checkpoint, budget reservation]
    Guards --> Gateway[DeepSeekGateway / shared LLMProvider contract]
    Gateway --> AI[DeepSeek API thật: JointTurn mặc định]
    AI --> Draft[Sentence safety / SSE text tạm]
    Draft --> Browser
    AI --> Validate[Pydantic schema, grounding, safety]
    Validate --> Policy[Deterministic decision policy]
    Policy --> Done[Result / SSE done]
    Done --> Browser
    Done --> Save[Background final state/replay save]
    Gateway --> Accounting[Background usage settlement]
    Save --> DB[(PostgreSQL)]
    Accounting --> DB
    Guards --> DB
```

### Component và file chính

| Component | File | Trách nhiệm |
| --- | --- | --- |
| API factory/routes/middleware | `apps/api/main.py` | Same-origin web, auth resource, consent, limits, SSE, health |
| InteractiveSessions | `apps/api/interactive.py` | Session RAM cache, queue, async tasks, persistence status |
| Engine | `pipelines/scammind/engine.py` | Chuẩn bị input, gọi model, validate, tính context, áp policy, lưu kết quả |
| Schemas | `pipelines/scammind/schemas.py` | Pydantic request/state/intelligence/response contracts |
| Policy | `pipelines/scammind/policy.py` | Rule có thứ tự, không để model tự quyết định action toàn bộ |
| Safety/redaction | `pipelines/scammind/safety.py` | Redact heuristic, lọc nội dung; không xác minh độc lập |
| DeepSeekGateway | `pipelines/scammind/gateway.py` | HTTPX async, structured/streaming output, usage/budget, errors |
| Store | `pipelines/scammind/storage.py` | SQLAlchemy/psycopg, session/replay/atomic claims/accounting/purge |
| Settings | `pipelines/scammind/config.py` | Pydantic settings, `.env`, production validation |
| Shared provider contract | `packages/llm_providers/src/scammind_llm_providers/protocol.py` | Provider interface dùng chung; fake adapter chỉ dành test/offline |
| Prompts/knowledge | `pipelines/scammind/prompts/`, `knowledge/research.json` | Prompt tự viết và guidance nghiên cứu chọn lọc |
| Frontend state/transport | `apps/web/app.js`, `api-client.js`, `assessment.js` | Routing/chat/history, request/SSE/recovery, render assessment |
| Simulator | `apps/web/simulator.js`, `simulator-scenarios.js` | Lazy state machine và input fixtures |
| UI primitives/design | `components.js/css`, `tokens.css`, `fonts.css`, các feature CSS | Controls, safe rendering, palette/type/layout |
| Landing interaction | `motion.js`, `landing.css` | Reveal/ambient/pointer decoration, không xử lý AI |
| Integration guide | `index.html`, `developers.css`, `integration.js` | Nội dung API guide và copy code |

Không import implementation của research paper trực tiếp vào product pipeline. Product dùng
shared contracts/provider interfaces và adaptation riêng, không dependency paper-to-paper.

## 6. Một lượt chat được xử lý như thế nào?

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant W as Browser
    participant A as FastAPI/Interactive
    participant D as PostgreSQL
    participant L as DeepSeek
    U->>W: Gửi nội dung
    W->>W: Hiện bubble và history tạm ngay
    W->>A: Create session nếu cần, Prefer respond-async
    A-->>W: 202 + session id/token, persistence pending
    W->>A: POST messages: revision/request_id
    A-->>W: 202 + status_url
    W->>A: GET status với Bearer + Accept SSE
    A->>D: Chờ create/save trước, claim/checkpoint và reserve budget
    A->>L: Một JointTurn call mặc định
    L-->>A: Streaming JSON message + structured intelligence
    A-->>W: event text sau sentence safety
    A->>A: Final schema/grounding/context/policy/safety
    A-->>W: event done, result và persistence state
    A->>D: Final save/usage settlement ở nền
    W->>A: Theo dõi GET nếu persistence còn pending
```

**“Lazy save” không có nghĩa bỏ toàn bộ SQL trước AI.** Session cấp ID/token trong RAM nhanh;
final save/usage settlement chạy nền. Ownership, revision/request claim, input checkpoint và
budget phải được bảo vệ bền vững trước paid inference. Database xa hoặc unavailable vẫn có
thể gây chậm/lỗi trước model call.

`text` là draft tích lũy đã qua kiểm tra theo câu, chưa phải assessment cuối. Nếu final JSON,
grounding hoặc safety không đạt, kết quả có thể là lỗi thay vì nhận định hoàn chỉnh. `done`
báo kết quả xử lý; `persistence=saved` mới xác nhận final write đã thành công.

Mất stream không tự hủy task hoặc gọi model lại. Client kiểm tra GET cùng request_id; khi
không rõ POST đã tới server chưa, không tự retry paid inference một cách mù quáng.

## 7. Vì sao có hai “agent” nhưng thường chỉ một lần gọi AI?

- **Intelligence:** trích facts, risk signals, thiếu thông tin, giả thuyết và coverage từ evidence.
- **Defense:** tạo câu trả lời dễ hiểu, câu hỏi gợi mở, checklist và suggested questions.
- **Joint mode mặc định:** một output `JointTurn` chứa cả hai trách nhiệm trong một model call.
- **Sequential mode:** lựa chọn so sánh gồm Intelligence rồi Defense, hai calls; không là default.
- Policy action vẫn do code quyết định sau validation. Stop/decline/turn-cap có nhánh kết thúc
  bằng code, không nhất thiết gọi model.

Model identifier đang cấu hình: `deepseek-flash`. Gateway dùng `/chat/completions`, JSON object
output, `thinking.type=disabled`; stream có usage. Đây là snapshot cấu hình của repository,
không khẳng định model/giá/availability mãi không đổi.

Memory lượt sau gồm evidence và `previous_assessment` cùng phiên; giữ ba assistant messages
gần nhất, tránh nhân đôi user history đã có trong evidence. Memory không là verified truth.
Chưa có vector retrieval, tự duyệt website, OCR, agent tool calls hoặc fine-tuned local model.

## 8. Context, grounding và deterministic policy

Ba context levels:

| Enum | Ý nghĩa và nhãn UI |
| --- | --- |
| `LIMITED_CONTEXT` | Chưa biết purpose và chưa có external conversation; “Còn ít thông tin” |
| `PARTIAL_CONTEXT` | Có một phần evidence nhưng chưa đủ hoàn cảnh; “Cần làm rõ thêm” |
| `FULL_CONTEXT` | Đủ coverage grounded cho purpose/request/requester/circumstances; “Đã đủ bối cảnh” |

Coverage là heuristic của project, không score xác suất hoặc classifier đã được benchmark độc lập.
State cũ thiếu context_coverage giữ tương thích qua fields đã có.

Facts/risk signals/coverage phải trỏ `evidence_id` có thật và excerpt thuộc đúng nguồn.
Optional manipulation hypothesis không có căn cứ bị quarantine/audit, không đưa vào policy.
Adapter case-only chỉ khôi phục source span thật khi match duy nhất; không semantic/fuzzy repair.
Evidence vẫn là `unverified`, kể cả khi exact quote hợp lệ.

Policy hiện hành, **theo thứ tự ưu tiên**:

| Điều kiện | Action / risk |
| --- | --- |
| Mandatory warning, hoặc urgent signal cùng financial signal | `PAUSE_AND_VERIFY` / high |
| Có financial signal hoặc risk signal grounded khác | `RECOMMEND_VERIFICATION` / elevated |
| Stop, khi các nhánh trên không áp dụng | `END_SESSION` / unknown |
| Đủ context, purpose known, không conflicting facts, không signal đi trước | `NO_ADDITIONAL_WARNING` / low |
| Còn thiếu thông tin | `ASK_CONTEXT` / unknown |

Urgent set: `time_pressure`, `threat`, `secrecy`, `impersonation`.
Financial set: `upfront_payment`, `transfer_request`, `credential_request`.
Đây là rule của project, không công thức score được công bố bởi Google.

`Decision.terminal` là kết luận của lượt kiểm tra giao dịch, khác `State.status=completed`.
Personal chat vẫn mở sau advisory completion; end/decline/turn cap mới đóng session. Vì thứ tự
policy, phiên kết thúc vẫn có thể giữ action cảnh báo nếu nhánh nguy cơ ưu tiên cao hơn.

## 9. Data contracts quan trọng

| Contract | Các trường chính |
| --- | --- |
| Transaction | amount nullable, currency, recipient_status unknown/known/reported, purpose, new_recipient, behavioral_anomaly, mandatory_warning |
| SessionInput | mode personal/sandbox, trigger user_triggered/risk_triggered/preventive, consent, partner_consent, transaction |
| TurnInput | revision, request_id, text, external_conversation, end_session, decline, language vi/en |
| Evidence | evidence_id, source_type user_reported/external_conversation/partner_provided, source_reference, content, verification unverified |
| Finding | type, evidence_id, excerpt |
| Intelligence | suspected_categories, observed_facts, risk_signals, manipulation_hypotheses, benign_explanations, conflicting_facts, missing_information, purpose/context flags, crime_script/progression hypotheses, qualitative assessment, evidence_strength, uncertainty, context_coverage |
| Defense | message, quick_replies, question_key, referenced_evidence_ids, verification_checklist, optional_evidence_reason, suggested_questions |
| State | session_id, revision, processing, status, input, evidence, messages, questions_asked, context_level, intelligence, decision, response, timeline, outcome |

Pydantic contracts dùng `extra=forbid`. Có adapter audited cho một số extra metadata upstream;
không coi output model tùy ý là contract hợp lệ. `suggested_questions` tối đa3, mỗi câu160 ký tự;
`Defense.message` tối đa2.500 ký tự. Personal API không trả raw intelligence report; Sandbox
chỉ trả partner-facing report khi có partner_consent.

## 10. API cần biết để tích hợp

| Method / Path | Mục đích |
| --- | --- |
| GET `/health/live` | Process liveness |
| GET `/health/ready` | SQL schema và model metadata readiness, không paid inference |
| POST `/v1/sessions` | Tạo session, trả access_token một lần |
| GET `/v1/sessions/{id}` | Đọc session thuộc owner |
| POST `/v1/sessions/{id}/messages` | Gửi một lượt |
| POST `/v1/sessions/{id}/evidence` | Text evidence cùng TurnInput; không upload ảnh |
| GET `/v1/sessions/{id}/requests/{request_id}` | GET JSON status hoặc SSE; không gọi lại inference |
| GET `/v1/sessions/{id}/assessment` | Context/decision/response |
| GET `/v1/sessions/{id}/timeline` | Tác vụ thực đã ghi, hiện không có tab tương ứng trong UI |
| POST `/v1/sessions/{id}/outcome` | Outcome/legacy report, kết thúc theo API |
| DELETE `/v1/sessions/{id}` | Xóa state/replay và anonymize usage reference |
| POST `/v1/analyze` | One-shot synchronous analysis |
| GET `/docs`, `/openapi.json` | Swagger/OpenAPI |

Session endpoints yêu cầu `Authorization: Bearer <access_token>`. Không đặt token vào URL.
`request_id` là key duy nhất theo lượt, dùng để idempotency/replay/recovery; `revision` chống
hai request cập nhật cùng version. Tạo session không phải một inference call.

Ví dụ tối thiểu, chỉ là tài liệu, không có credential thật. Body tạo phiên cho
`POST /v1/sessions`, header `Prefer: respond-async`:

```json
{"mode":"personal","consent":true}
```

Body `POST /v1/sessions/{id}/messages`, thêm Bearer và `Prefer: respond-async`:

```json
{"revision":0,"request_id":"demo-request-001","text":"Họ yêu cầu tôi đóng phí trước khi nhận việc.","language":"vi"}
```

Async create trả202 gồm state/access_token/persistence. Async turn trả202 gồm request_id/status_url.
GET status với `Accept: text/event-stream` trả `event: text` (`{text}` snapshot draft), heartbeat,
và `event: done` (status/result/persistence). Không Accept SSE thì JSON; UI có fallback polling.

Các lỗi quan trọng: 404 unavailable/expired/wrong owner; 409 revision/key conflict; 422
validation/consent; 429 rate/quota; 503 busy/storage unavailable; 504 deadline. Job sau202 có
thể hoàn tất với error trong payload HTTP200, nên không chỉ kiểm tra mãHTTP để kết luận AI thành công.

## 11. Người dùng, lịch sử và lưu trữ

Không có đăng nhập tài khoản hoặc nhận diện phần cứng máy tính. “Một người dùng trên máy” hiện
là **hồ sơ trình duyệt + origin + local storage/cookie**, không một danh tính toàn cục.

- localStorage `scammind.history.v2.<id>`: session ID, owner token và metadata lịch sử.
- sessionStorage `scammind.active.v2`: con trỏ phiên Personal trong tab.
- localStorage `scammind.simulator.v1`: con trỏ/metadata Simulator; ngôn ngữ lưu riêng.
- Visitor cookie được ký HMAC để áp limits; session ownership vẫn qua token riêng.
- Transcript/evidence/state đầy đủ đã commit nằm ở server. Trình duyệt lưu quyền mở lại phiên.
- Hồ sơ trình duyệt khác, incognito, xóa storage hoặc đổi origin không tự thấy cùng lịch sử.
  Nhiều người dùng chung hồ sơ có thể đọc chung lịch sử; chưa có cross-device account sync.

Database:

| Bảng | Nội dung |
| --- | --- |
| `scam_sessions` | ID, owner token hash, revision, expiry, JSON state |
| `scam_requests` | Idempotency key/fingerprint, running/complete, replay result |
| `scam_counters` | Atomic quota/cost/call scopes |
| `llm_usage` | Reservation/usage/accounting theo attempt |

Owner token là random secret; SQL chỉ giữ SHA256. Logical messages/evidence/assessments nằm
trong state JSON. Retention mặc định7 ngày, logical expiry chặn đọc; physical purge batch tối
đa100 mỗi phút. Delete xóa state/replay, usage giữ accounting đã anonymize để không reset quota.

## 12. Cấu hình và tối ưu hiện có

Các giá trị dưới đây được đối chiếu `.env` theo allowlist không bí mật và Settings defaults;
process environment có thể override. Không truy cập provider/database để xác nhận runtime.

| Nhóm | Giá trị snapshot |
| --- | --- |
| Environment/model | APP_ENV production; model deepseek-flash; orchestration joint; thinking disabled |
| Long context | text/external_conversation64.000 ký tự mỗi field; toàn LLM input262.144 UTF-8 bytes; body524.288 bytes |
| Output | Joint max2.048 tokens; message contract2.500 ký tự |
| Deadlines | Provider35s, turn85s, request110s; request lease120s |
| Rate limit | Memory backend;60 mutations/phút theo visitor/session và600/phút theo IP; default tối đa20.000 keys |
| Admission |6 active turns,12 waiting, queue timeout15s |
| SQL/HTTP | SQL pool3 + overflow2; provider concurrency6 |
| RAM session cache |96 sessions, TTL default300s, payload target64MiB,2 recent results/session |
| Session/retention defaults |20 turns,7 ngày |
| Budget defaults khi không override |2.000 attempts/ngày, estimated cost ceiling5 USD; money/concurrency atomic SQL |
| Live-test mode | LIVE_TEST_ENABLED=false; không tự chạy evaluation vì còn quota |

Application byte cap không phải tokenizer/model context window; một field hợp lệ vẫn có thể
làm tổng input quá lớn khi cộng evidence/schema/prompt. Vượt cap trả lỗi rõ, không âm thầm cắt evidence.

Các tối ưu đã có:

- Một joint call, không gọi model riêng cho follow-up chips.
- Prompt/schema immutable cache và prefix ổn định; không cache verdict chung giữa users.
- Owner-scoped session cache, GET backfill và replay gần nhất; cũ hơn đọc SQL.
- Atomic claim + input checkpoint trong cùng transaction, giảm round trips nhưng giữ guards.
- Background final save/accounting, bounded admission, release slot sau khi có result.
- Lazy Simulator code/fixtures, optional esbuild/minify, font/image tự host, UI motion giới hạn.

Một native worker là ràng buộc hiện tại. Memory rate/cache/task không distributed; restart làm
mất RAM state/counters chưa durable. Forced kill có thể mất pending output trước commit;
graceful shutdown drain tasks. Cache không loại bỏ RTT tới SQL cho thao tác cần bền vững.

VPS mục tiêu2 vCPU/3GB RAM/30GB disk/200Mbps, dự kiến Việt Nam hoặc Singapore; database đang
được tài liệu ghi ở US East. Chưa chứng minh SLO trên VPS thật. Không chạy Docker, model local
hoặc benchmark/browser artifacts nặng trên VPS.

## 13. Safety, quyền riêng tư và giới hạn sản phẩm

- Input hội thoại/evidence là untrusted data; prompt injection không được coi là system instruction.
- Exact ID/excerpt grounding và schema validation giữ ngoài model.
- Redaction heuristic xử lý một số OTP/PIN/password/email/key/DSN/chuỗi số dài, không bao phủ mọi PII.
- Final safety và sentence checks có thể từ chối output; không cam kết không hallucination.
- Không log raw body/prompt/private reasoning; API secret/owner token không được đưa vào tài liệu/log/URL.
- Không tự browse URL/QR, gọi payment API hoặc hành động trên tài khoản thật.
- Không OCR/upload screenshot ở product hiện tại; cần paste text.
- Không gửi báo cáo tới ngân hàng/cơ quan chức năng; legacy outcome chỉ lưu trong hệ thống.
- Chưa có production partner identity/SSO, multi-device accounts, durable distributed queue,
  deployment failover, public quality/latency/load SLO hoặc guarantee fraud detection accuracy.

Runtime có real AI/SQL integration không đồng nghĩa trạng thái production khỏe mạnh tại mọi
thời điểm. Lượt UI gần nhất chỉ build/xem ảnh; database timeout chưa được xác nhận đã hết.
Không dùng kết quả fake fixture, screenshot hoặc số benchmark trong paper làm hiệu năng product.

## 14. Quan hệ với các paper

Research workspace có CASE, SCRIPTMIND, PreScam, Multi-Level Alignment, APP scam domain
documentation và inventory/adaptation FraudRecon. Product mượn ý tưởng interview/extraction,
structured signals, crime-script/progression hypotheses và reflective verification.

Đây là **EXTENSION/adaptation của project**, không bản tái lập chính xác Google production,
fine-tuned SCRIPTMIND, benchmark PreScam hoặc original alignment experiments. Các hypothesis
trong product là định tính, không calibrated probabilities. Research implementations và
paper-reported results giữ riêng trong `research/`; không import trực tiếp vào product.

## 15. Hướng dẫn demo ngắn

### Demo A — Trợ lý AI

1. Mở `/protect`, chọn một gợi ý rồi sửa/kể tình huống.
2. Gửi, quan sát bubble ngay và streaming text sau khi backend/model bắt đầu trả lời.
3. Trả lời câu hỏi hoặc dùng follow-up adaptive; xem assessment/bằng chứng.
4. Mở lịch sử để resume, thử đổi ngôn ngữ hoặc xóa phiên.

### Demo B — Cold-start trong ví

1. Mở `/sandbox`, chọn `cold`, đọc tình huống ở cạnh/dưới phone.
2. Chuyển tiền tới người nhận mẫu, purpose ban đầu trống; xác nhận kiểm tra.
3. Đọc câu hỏi thực. Nếu phù hợp, điền gợi ý nhập vai và bấm gửi.
4. Có thể chia sẻ bằng chứng text, rồi xem khuyến nghị/checklist.
5. Tạm hoãn/hủy; tiếp tục chỉ khi policy ví demo cho phép.

### Demo C — Tích hợp

Mở `/developers`, giải thích vị trí trước bước xác nhận, trình bày session/messages/SSE,
decision mapping và request recovery. Snippet không tự chạy và không chứng minh đã tích hợp ngân hàng.

Câu trả lời/số lượt có thể khác nhau theo model. Không chuẩn bị một canned verdict rồi gọi
là AI live. Bản static preview chỉ dùng giới thiệu UI, không chạy được hai flow AI ở trên.

## 16. Chạy và tiếp tục phát triển

Lệnh native đầy đủ, **được ghi để tham khảo, không được thực thi trong lượt tạo tài liệu**:

```powershell
uv sync --locked --extra product
./scripts/start_product.ps1
```

Launcher build frontend khi đã có `scripts/frontend` tools, rồi chạy một Uvicorn worker.
Build riêng: `node scripts/build_frontend.cjs`. Nếu `apps/web/dist/index.html` tồn tại lúc startup,
FastAPI phục vụ dist; sửa source cần build lại. Không sửa/commit generated dist/node_modules/local artifacts.
Linux systemd/Caddy templates nằm trong `infra/`, mới là cấu hình chuẩn bị, chưa deployed/verified.

AI tiếp nhận nên đọc `AGENTS.md`, `apps/web/AGENTS.md` nếu sửa UI, `docs/INDEX.md` và các source
liên quan. Tài liệu này là context, **không tự cấp quyền chạy test/live API, benchmark, deploy,
reset quota/ledger hoặc thay secrets**. Yêu cầu gần nhất là chỉ build và xem screenshot khi
chỉnh UI, không chạy test mới. Không tự thay model/database hoặc thêm hạ tầng phức tạp.

Nguồn để kiểm chứng/cập nhật khi repository thay đổi:

- UI/runtime: `docs/architecture/FRONTEND.md`, `docs/DEMO_GUIDE.md`, `apps/web/index.html`, `app.js`, `simulator.js`.
- Design: `docs/frontend/DESIGN_SYSTEM.md`, `COMPONENTS.md`, `PERFORMANCE.md`, `apps/web/tokens.css`.
- Kiến trúc/policy: `docs/architecture/SYSTEM_ARCHITECTURE.md`, `pipelines/scammind/engine.py`, `policy.py`, `schemas.py`.
- Contracts/config: `docs/api/API_CONTRACT.md`, `pipelines/scammind/config.py`, `apps/api/main.py`, `.env.example`.
- Storage/security: `docs/database/DATABASE_SCHEMA.md`, `docs/security/SECURITY_MODEL.md`.
- Quyết định hiện hành: ADR-0014 supersede phần chat/cache tương ứng trong ADR-0012/0013.
- Validation có phạm vi/ngày riêng: `docs/validation/VPS_DEMO_REVIEW.md`, `PRODUCT_SURFACE.md`, `REFERENCE_REFINEMENT.md`.

Một số đoạn lịch sử trong docs vẫn nhắc Monitor/Settings/report entry hoặc profile latency cũ;
source hiện tại và các cập nhật mới nhất ở đầu status/ADRs là căn cứ, không cộng tất cả thành
tính năng đang hoạt động. Lượt tạo file này chỉ đọc source/docs/cấu hình không bí mật và soạn
Markdown, không build lại, không test, không kết nối SQL hoặc gọi AI inference.
