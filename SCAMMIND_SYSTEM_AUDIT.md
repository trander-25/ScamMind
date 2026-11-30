# ScamMind · Tổng quan hệ thống và rà soát triển khai

**Ngày đối chiếu 30/11/2026.** Tài liệu này mô tả ScamMind từ mã nguồn, cấu hình đang chạy và kết quả kiểm tra thực tế. Có thể đưa riêng file này cho một AI khác để đánh giá mức độ phù hợp với định hướng sản phẩm B2B2C và phòng vệ nhận thức thích ứng.

## 1. Kết luận

ScamMind đã có một luồng demo chạy thật. Phone Simulator lấy dữ liệu do **Mock Partner** cấp, gửi yêu cầu qua FastAPI, đi vào **cùng ScamMind Core** với Trợ lý AI và gọi **DeepSeek** khi cần phân tích. Phiên AI, nội dung đã qua redaction, kết quả cấu trúc và việc ghi nhận usage dùng **PostgreSQL thật**. Giao dịch thông thường đi qua quy tắc xác định ở server và hoàn tất bằng kết quả mô phỏng, nên không cần gọi AI.

Kiến trúc khớp phần lớn định hướng ban đầu. ScamMind hỗ trợ người dùng hiểu lý do mình tin một yêu cầu, nhận diện áp lực hoặc thao túng và tìm cách kiểm chứng độc lập. Ngân hàng hoặc ví sở hữu tài khoản, tín hiệu tài chính, kiểm soát bảo mật và quyết định thanh toán. Demo chưa có đối tác thật nên các đầu vào và quyết định thuộc phía ví được mô phỏng bằng fixture. REST API cho đối tác đã có ranh giới xác thực cơ bản, còn hợp đồng dữ liệu và quyền truy cập cần hoàn thiện trước tích hợp thật.

**Hai phiên bản cần phân biệt.** Workspace đang ở `develop`, HEAD `7eaa876` cộng thay đổi local chưa commit. Web local chạy source đang rà soát, trả 12 tình huống và có API rà soát thanh toán. Website public lúc kiểm tra trả 9 tình huống và chưa có API này, phù hợp với bản deploy trước. Kết quả đo mới trong file áp dụng cho local. [Báo cáo triển khai public trước đó](docs/validation/VPS_DEPLOYMENT_2026-11-30.md)

| Lớp | Trạng thái quan sát được |
| --- | --- |
| Giao diện, luồng nhập liệu, chọn tình huống, lịch sử tách riêng | Hoạt động trên bản local. |
| Thông tin người nhận, số dư, phí, tín hiệu giao dịch, tạm giữ, chặn, rà soát và kết quả chuyển tiền | Synthetic ở Mock Partner. |
| Context management, câu hỏi thích ứng, phân tích bằng chứng, khuyến nghị và safety validation | Code thật. Lượt smoke đi qua Core thật và DeepSeek thật. |
| Lưu trữ phiên AI, replay, hạn mức sử dụng | PostgreSQL thật. |
| Biên nhận demo của lần chuyển tiền không dùng AI | Kết quả do Mock Partner trả. Biên nhận được lưu trong trình duyệt, attempt ở RAM của worker. |
| Tích hợp một tổ chức tài chính thực tế | Chưa có đối tác. Authenticated REST API có trên bản chạy, chưa có pilot với hệ thống tài chính. |
| Chất lượng phòng vệ ở quy mô thực tế | Chưa được xác lập. Một lượt smoke xác minh luồng hoạt động, độ trễ của lượt đó và cơ chế lưu. |

## 2. Phạm vi và cách đọc bằng chứng

- **Đọc mã nguồn** từ hai cửa vào Personal và Simulator qua phần khởi tạo app, endpoint, registry bất đồng bộ, Mock Partner, Engine, prompt, policy, gateway, storage, security và cấu hình triển khai. Đối chiếu manifest, import boundary, registry nghiên cứu và các báo cáo cũ.
- **Kiểm tra runtime đọc** qua `/health/ready`, `/openapi.json` và `/v1/demo/scenarios` trên local và public. Readiness kiểm kết nối SQL và đối chiếu model trong `GET /models` của DeepSeek. Chữ `ready` không thay thế một lượt inference.
- **Một lượt inference thật** qua đường Simulator local, có SSE và xác minh lưu durable. Đầu vào do người rà soát tự tạo. Phiên thử đã được xóa qua owner API, giữ bản ghi usage theo chính sách hiện hành.
- **Kiểm tra hồi quy hẹp** quanh ranh giới package, streaming, queue/cache/ownership và API. Kết quả thực tế ở mục 11. Phần offline của các paper được rà ở mức tổ chức và kết nối với sản phẩm, không tái lập thí nghiệm của từng paper.

Các trạng thái như “đã triển khai”, “đã kiểm runtime” và “đã xác minh hiệu quả” trong file có phạm vi riêng. Những chi tiết về dữ liệu, nhánh và cấu hình là ảnh chụp tại thời điểm kiểm tra.

## 3. Tổ chức repository

| Vị trí | Trách nhiệm chính | Nhận xét |
| --- | --- | --- |
| `apps/web` | HTML/CSS/JavaScript cùng origin, tiếng Việt/Anh, tích hợp API, UI Simulator, chat, assessment, design tokens và reusable primitives | Dùng `client.js` làm entry, lazy-load dữ liệu và code Simulator. Có static build bằng esbuild và fallback source. |
| `apps/api` | FastAPI composition root, HTTP contract, ownership, rate limit, SSE, interactive job registry và Mock Partner | Ranh giới file có ý nghĩa. `main.py` vẫn chứa nhiều nhóm route và middleware trong một factory. |
| `pipelines/scammind` | Product contracts, engine, entry router, policy, guidance reconciliation, safety, DeepSeek gateway, storage | Đây là logic sản phẩm thực thi. Không phụ thuộc implementation trong các paper. |
| `packages/contracts`, `packages/llm_providers` | Shared contracts và provider protocol, adapter fake trung lập cho offline | Production tạo `DeepSeekGateway` ở API, không chọn fake dựa vào scenario. Factory từ chối inject store/provider khi `APP_ENV=production`. |
| `research`, `evaluation`, `configs` | Research packages, registry nguồn, fixture đánh giá và cấu hình thí nghiệm | Nghiên cứu tách khỏi runtime. Không tự tải dataset hay chạy mô hình paper khi demo. |
| `tests`, `scripts` | Kiểm thử mã, start/build, smoke, provisioning, đóng gói | `uv.lock` và toolchain frontend có lock. Một số script kiểm thử là offline, giống nhau về tên nhưng khác phạm vi với live smoke. |
| `infra` | Service unit, reverse proxy và hướng dẫn host | Đường deploy hiện dùng Uvicorn native dưới systemd và Nginx. Repo có artifact đóng gói khác phục vụ tham chiếu. |
| `docs`, `PLANS.md` | Architecture, API, ADR, domain, kết quả từng milestone | Nguồn tốt cho lịch sử quyết định. Một số đoạn snapshot cũ vẫn xuất hiện cạnh trạng thái mới, nên cần đối chiếu code/revision. |

Dependency mong muốn là `frontend → HTTP API → Core → provider/storage`. Registry trong `apps/api/interactive.py` phục vụ transport, queue và cache. `apps/api/mock_partner.py` sở hữu fixture và quyết định thanh toán mô phỏng. Các package nghiên cứu dùng chung một số contract/provider interface và nằm ngoài đường chạy. Static audit không thấy runtime import implementation paper. Test package boundary đang có phạm vi nhỏ hơn toàn bộ ma trận dependency. [Dependency rules](docs/architecture/DEPENDENCY_RULES.md) · [Workspace manifest](pyproject.toml) · [Registry nghiên cứu](research/registry.yaml)

## 4. Kiến trúc chạy

```mermaid
flowchart LR
    Person[Kiểm tra an toàn] --> Sessions[FastAPI Session API]
    Phone[Ví demo] --> Demo[Demo API]
    Demo --> Mock[Mock Partner Adapter]
    Mock --> Fixtures[Synthetic context và quyền thanh toán]
    Demo --> Entry[Deterministic entry router]
    Demo -->|Cần hỗ trợ| Sessions
    Partner[Backend đối tác khi tích hợp] -->|X-Partner-Key| PartnerAPI[Partner REST API]
    PartnerAPI --> Entry
    PartnerAPI --> Sessions
    Sessions --> Jobs[InteractiveSessions]
    Jobs --> Engine[ScamMind Engine]
    Engine --> Gateway[DeepSeekGateway]
    Gateway --> DeepSeek[DeepSeek chat completions]
    Jobs --> Store[SQLAlchemy Store]
    Engine --> Store
    Gateway --> Store
    Store --> DB[PostgreSQL]
    Jobs -->|SSE và trạng thái lưu| Sessions
    Demo -->|Rà soát và kết quả| Mock
```

Hai bề mặt lấy **cùng HTTP response** nhưng có cách trình bày khác nhau. Personal hiện chat, đánh giá và gợi ý tiếp theo. Simulator đặt câu hỏi và gợi ý vào luồng ví, rồi chuyển việc xác nhận lại cho Mock Partner. Trang Tích hợp hiển thị hướng dẫn và mẫu cURL. Mẫu tài liệu không tự chạy API. Home là nội dung giới thiệu. [Frontend](docs/architecture/FRONTEND.md) · [Kiến trúc Sandbox](docs/architecture/SANDBOX_ARCHITECTURE.md) · [Composition root](apps/api/main.py)

### Ai cấp dữ liệu và ai có quyền quyết định

| Dữ liệu hoặc hành động | Nguồn và quyền |
| --- | --- |
| Tài khoản, loại ví/ngân hàng, số dư, phí, masked reference | Mock Partner cấp fixture trong Sandbox. Khi tích hợp thật, nguồn là hệ thống thanh toán của đối tác. |
| Receiver Risk | Nhãn synthetic độc lập `green/yellow/red/unknown`. Màu xanh thể hiện chưa ghi nhận rủi ro trong mẫu, không xác minh tài khoản an toàn. |
| Transaction Risk | `normal/suspicious/high_risk/unknown`. Nhãn người nhận xanh vẫn có thể đi cùng giao dịch bất thường. |
| Partner Payment Status | `allowed/review_required/temporarily_held/blocked`. Mock Partner quyết định ở Sandbox. Đối tác thật sở hữu quyền của giao dịch thật. |
| Sự việc, lý do chuyển tiền, nội dung hội thoại | Thông tin người dùng nhập hoặc chủ động chia sẻ. Role, tên scenario và nội dung chưa chọn chia sẻ không được đưa vào prompt. Một mục đích mẫu hiển thị ở form có thể trở thành ngữ cảnh nếu người dùng giữ và xác nhận. |
| Context Level, dấu hiệu thao túng và khuyến nghị | ScamMind Core dựa trên nội dung được cung cấp và tín hiệu server. Không có endpoint ScamMind authorize, execute hoặc unblock giao dịch. |
| Payment outcome | Do Mock Partner trả. Khi khuyến nghị là `PAUSE_AND_VERIFY`, chính sách ví mô phỏng có thể tạm hoãn lần xác nhận. Điều đó không cấp cho Core quyền khóa/mở tiền thật. |

[Mock Partner Adapter](apps/api/mock_partner.py) · [Fixture](apps/api/mock_partner_scenarios.json) · [Data contracts](pipelines/scammind/schemas.py)

## 5. Demo từ thao tác đến kết quả

### Kiểm tra an toàn

1. Người dùng mở `/protect` và nhập một tình huống. Browser tạo phiên ở `POST /v1/sessions` khi gửi, gắn owner token và request ID.
2. `POST /v1/sessions/{id}/messages` tiếp nhận lượt. Browser có thể hiển thị nội dung người dùng ngay trong chat, rồi chờ text stream và kết quả cuối.
3. Câu trả lời có thể là một câu hỏi để làm rõ điều quan trọng, khuyến nghị kiểm chứng hoặc đề nghị tạm dừng. Assessment đọc state đã được policy và safety kiểm tra. Gợi ý tiếp theo nếu có được lấy từ `Defense.suggested_questions`.
4. Có thể tiếp tục sau một khuyến nghị terminal cho lượt đó, miễn phiên Core vẫn `active`. Lịch sử chat riêng theo browser profile. Mở lại tải dữ liệu bằng owner token.

### Mô phỏng giao dịch

1. `/sandbox` lazy-load UI và `GET /v1/demo/scenarios`. Chọn tình huống, xem nhãn người nhận, chọn loại tài khoản mẫu hoặc sửa amount đều chưa gọi AI.
2. Ở bước xem lại, `POST /v1/demo/entry` xác thực scenario, số VND nguyên dương và số tiền cộng phí trong số dư. Server ký tham chiếu attempt. Browser không tự gửi lại risk flag để quyết định quyền thanh toán.
3. Luồng thường hoặc câu trả lời sàng lọc thông thường đi thẳng tới `payment-outcome` khi đủ điều kiện. Luồng cần ngữ cảnh mở `POST /v1/demo/sessions`, rồi dùng chung endpoint `messages` và SSE. Nội dung AI phụ thuộc vào thông tin người dùng thực sự gửi.
4. Luồng do ví yêu cầu rà soát dùng `payment-review`. Người dùng xác nhận riêng sau khi được cấp quyền. Một hard block vẫn giữ khi xin tư vấn, đóng màn hoặc hoàn thành hỏi đáp.
5. `payment-outcome` xác nhận biên nhận, từ chối khi còn hold/review hoặc thiếu điều kiện. Cùng action lặp lại trả kết quả trước đó trên cùng attempt. UI hiển thị trạng thái tiếng Việt/Anh. Lịch sử ví tách khỏi chat. Kết quả đã có được hiển thị dưới dạng biên nhận, kể cả khi phiên legacy đã lưu JSON.

| Tình huống chính | Bước quan sát | Khi nào DeepSeek chạy |
| --- | --- | --- |
| Chia tiền ăn với bạn | Xem lại → xác nhận → biên nhận | Không gọi |
| Đóng phí nhận việc | Câu hỏi ngắn về mục đích. Mô tả khoản phí và điều người tuyển dụng yêu cầu để nhận hướng dẫn sát tình huống. | Khi sàng lọc yêu cầu làm rõ hoặc người dùng xin hỗ trợ |
| Người lạ nhờ chuyển tiền | Mở nhãn vàng, chọn tự kiểm tra hoặc hỏi ScamMind | Chỉ khi chọn hỗ trợ |
| Khoản chuyển khác thường | Nhãn có thể xanh, ví vẫn yêu cầu rà soát | Khi người dùng chọn hỗ trợ trong nhánh rà soát local |
| Ví tạm giữ | Dừng, hỏi, hoặc nhận kết quả rà soát từ ví. Xác nhận lại khi ví chuyển sang `allowed`. | Khi chọn hỏi |
| Ví chặn | Hiển thị chặn. Có thể xin hướng dẫn kiểm chứng hoặc dừng. | Khi chọn hỏi |

Sáu tình huống bổ sung gồm ví xử lý thất bại, mục đích thông thường có hỏi nhanh, chia sẻ vài tin nhắn, chia sẻ đoạn hội thoại, từ chối bổ sung ngữ cảnh và tự tạo tình huống. [Hướng dẫn demo](docs/DEMO_GUIDE.md) · [Mã Simulator](apps/web/simulator.js)

## 6. Engine xử lý một lượt như thế nào

### 6.1 Tiếp nhận và checkpoint

`SessionInput` định nghĩa `mode`, `trigger`, consent flags và transaction/partner context. `TurnInput` mang `revision`, `request_id`, text hoặc hội thoại ngoài, ngôn ngữ, `decline` và `end_session`. `revision` ngăn hai lượt cùng ghi lên một phiên. Fingerprint của request cho phép replay đúng nội dung và phát hiện reuse với payload khác.

Với `Prefer: respond-async`, server tạo phiên hoặc nhận lượt qua HTTP 202. `InteractiveSessions` xếp việc theo session, giới hạn queue, chờ SQL tạo phiên và giữ job đang chạy trong RAM. `Engine.turn` che dữ liệu nhạy cảm bằng các rule hiện có, gắn dữ liệu vào `Evidence`, sau đó `Store.claim` ghi checkpoint và claim request trong một giao dịch DB. Create, claim/checkpoint và giữ chỗ ngân sách vẫn đứng trước inference. Việc trả 202 giúp frontend phản hồi sớm, không loại bỏ các phụ thuộc này.

### 6.2 Input đưa vào model

`Engine.system_prompt` nạp prompt theo task/ngôn ngữ, JSON Schema từ Pydantic, guidance từ `knowledge/research.json` và các chiến lược ở `knowledge/interventions.json`. Prompt được cache theo task, locale và schema.

Payload cho JointTurn chứa transaction đã chuẩn hóa, evidence IDs và excerpts đã che dữ liệu theo rule, câu hỏi đã hỏi, context level, tối đa ba assistant message gần nhất, `previous_assessment` nếu có và `partner_context` do server gắn. Structured memory phải được đối chiếu với evidence qua các lượt. Thiết kế hiện gửi toàn bộ evidence tích lũy của phiên, cộng phần nhớ và assistant message gần nhất.

### 6.3 Gọi provider và nhận kết quả cấu trúc

`DeepSeekGateway` dùng `httpx.AsyncClient` và connection pool. Nó reserve ngân sách SQL trước khi POST `/chat/completions` đến base URL cấu hình. Request dùng model ID từ Settings, JSON-object response format, thinking disabled và giới hạn output tokens. Đường stream nhận usage nếu upstream trả. Usage được settle sau khi phản hồi tới. Streaming path không tự retry HTTP sau lỗi upstream, còn đường non-stream có bounded retry cho 429/5xx theo cấu hình.

Default `joint` tạo **một** request inference cho hai trách nhiệm. `JointTurn.intelligence` là phân tích cấu trúc. Phần `Defense` cùng object trả message, câu hỏi, lựa chọn và hướng dẫn. `sequential` tồn tại dưới dạng cấu hình cho hai lần gọi lần lượt. Một số bước kết thúc phiên có thể chạy deterministic mà không gọi provider.

| Thành phần output | Mục đích |
| --- | --- |
| `Intelligence` | Facts, risk signals, hypotheses, giải thích thông thường, thiếu thông tin, coverage, uncertainty, trạng thái crime script/progression và cognitive context. |
| `CognitiveContext` | Mục đích, mối quan hệ, căn cứ tin tưởng, lợi ích kỳ vọng, áp lực, đe dọa, bí mật và tình trạng xác minh. Các finding đi kèm nguồn. |
| `Defense` | Message, `question_key`, quick replies, ID bằng chứng được tham chiếu, checklist, lý do xin thêm dữ kiện và tối đa ba câu gợi ý hỏi tiếp. UI ví dùng tối đa ba quick replies. |
| `Decision` | Server tính risk/action, lý do, `terminal`, `intervention_required` và strategy. Đây là khuyến nghị trong phiên. |

### 6.4 Validation, grounding và mức ngữ cảnh

1. Gateway đọc JSON và validate schema. Adapter có thể bỏ trường thừa đã ghi nhận trong timeline. Sai enum, sai kiểu hoặc thiếu trường không được suy diễn sửa thành kết quả hợp lệ.
2. Core đối chiếu mỗi `Finding.evidence_id` và đoạn trích với evidence thực có. Một span khác hoa/thường được canonicalize nếu khớp duy nhất. Optional manipulation hypothesis thiếu grounding có thể bị loại, còn lỗi ở facts, risk signals, coverage và cognitive fields có thể làm lượt fail.
3. Nếu `context_coverage` hiện diện, code dùng coverage của `purpose/request/requester/circumstances` để tính lại `purpose_known` và `sufficient_context`. `LIMITED_CONTEXT` và `PARTIAL_CONTEXT` phản ánh evidence/mục đích hiện có. `FULL_CONTEXT` cần vừa biết mục đích vừa đủ coverage theo rule trên hoặc theo cờ model khi coverage vắng mặt.
4. Đoạn trích khớp chứng minh nguồn văn bản, chưa chứng minh sự kiện đúng hoặc label của dấu hiệu đúng về ngữ nghĩa. Context Level khác Risk Level và không phải tiền điều kiện chung để bảo vệ người dùng.

### 6.5 Policy và phản hồi cuối

Rule lấy các loại risk signal đã qua kiểm tra bằng chứng. Bảng theo thứ tự ưu tiên trong `decide`.

| Điều kiện | Hành động chính |
| --- | --- |
| Yêu cầu credential hoặc tín hiệu thúc ép/đe dọa/bí mật/giả danh đi cùng yêu cầu tài chính | `high`, `PAUSE_AND_VERIFY`, có thể khuyên dừng ngay |
| Tín hiệu có ý nghĩa như phí trước, ép thời gian hoặc yêu cầu truy cập từ xa | `elevated`, `RECOMMEND_VERIFICATION` |
| Người dùng kết thúc, từ chối cung cấp thêm hoặc đến giới hạn lượt, nếu chưa có rule ưu tiên hơn | `END_SESSION` |
| Còn cảnh báo hoặc kiểm soát bắt buộc của đối tác, chưa có căn cứ nâng thêm mức nhận định | `RECOMMEND_VERIFICATION`, risk riêng của Core có thể vẫn `unknown` |
| Model nêu một thiếu hụt có thể thay đổi hướng dẫn, có lý do và thông tin thiếu cụ thể | `ASK_CONTEXT`, hỏi một điểm |
| Các nhánh còn lại | `NO_ADDITIONAL_WARNING`. Mức `low` cần đủ ngữ cảnh và giải thích thông thường. |

Sau policy, `reconcile` có thể sửa câu mâu thuẫn, thêm hướng dẫn dừng/xác minh, giữ thông báo hard block, bỏ quick replies khi không cần hỏi và thêm gợi mở dựa vào căn cứ tin tưởng hoặc cách giải thích khác. Final validation kiểm message, tham chiếu evidence, hướng dẫn, quick replies và các đề xuất. Validation có thể từ chối nếu output chứa URL, số dài, yêu cầu cung cấp bí mật hoặc lặp `question_key`. Lượt lỗi trả trạng thái không hoàn tất và mã lỗi hữu ích để tiếp tục. Các cờ `Decision.terminal` và `State.status` có ý nghĩa khác nhau, trong đó cờ đầu là xong hướng dẫn của một lượt.

### 6.6 Streaming và lưu kết quả

DeepSeek trả JSON theo dòng sự kiện. Gateway chỉ trích tiền tố của trường `message` khi trường này đứng đầu object. Core giữ phần câu chưa hoàn chỉnh, lọc nội dung draft và thêm thông điệp bảo vệ khi có cổng đối tác. Draft có thể hiện trước khi toàn bộ bằng chứng và kết quả đã được kiểm xong. Sau reconciliation, SSE gửi `done`. Client nhờ status API để phục hồi khi mất stream và kiểm tra `persistence`. SQL lưu cuối sau khi có thể trả kết quả cho browser. Queue trong tiến trình có thể mất job chưa commit khi bị kill.

[Engine](pipelines/scammind/engine.py) · [Joint prompt](pipelines/scammind/prompts/joint.md) · [Policy](pipelines/scammind/policy.py) · [Safety](pipelines/scammind/safety.py) · [Reconciliation](pipelines/scammind/interventions.py) · [Gateway](pipelines/scammind/gateway.py) · [Transport client](apps/web/api-client.js)

## 7. API cho đối tác và vòng đời dữ liệu

| Endpoint | Vai trò |
| --- | --- |
| `POST /v1/partner/entry` | Backend có `X-Partner-Key` gửi transaction và partner context. Nhận `EntryResult` từ deterministic entry policy, không gọi AI. |
| `POST /v1/partner/sessions` | Tạo phiên cùng trusted context, consent và mode `partner` do API gắn. Nhận session/owner token. |
| `POST /v1/sessions` | Tạo phiên personal hoặc advisory legacy. Trusted partner context cần route riêng. |
| `POST /v1/sessions/{id}/messages`, `/evidence` | Cập nhật phiên đúng owner, revision và request ID. |
| `GET /v1/sessions/{id}`, `/assessment`, `/timeline`, `/requests/{request_id}` | Lấy state, assessment, operational timeline hoặc trạng thái lượt/SSE theo owner token. |
| `POST /v1/analyze` và `POST /v1/sessions/{id}/outcome` | Đường tương thích cho phân tích một lần và ghi chú kết thúc phiên. Ghi chú vẫn thuộc session, không có luồng gửi báo cáo ra tổ chức khác. |
| `DELETE /v1/sessions/{id}` | Xóa phiên theo quyền sở hữu. |
| `GET /v1/demo/scenarios`, `POST /v1/demo/entry`, `/sessions`, `/payment-status`, `/payment-review`, `/payment-outcome` | Hợp đồng riêng của Mock Partner, dùng để chứng minh luồng ngay cả khi chưa có đối tác. |

Đối tác thật có thể thay Phone Simulator bằng UI của họ và thay fixture bằng ngữ cảnh từ backend của họ. Họ giữ key ở backend, tự thực hiện kiểm soát bảo mật và gọi Core qua API. `DEMO_ENABLED=false` bỏ đăng ký nhóm demo và không khởi tạo adapter. Personal, Partner API và Engine không phụ thuộc Demo Adapter để hoạt động. Authenticated route đã tồn tại, nhưng chưa có pilot đối tác hay đồng bộ trạng thái giao dịch ngoài hệ thống.

### Dữ liệu lưu ở đâu

| Vùng lưu | Nội dung và ràng buộc |
| --- | --- |
| `scam_sessions` | Snapshot Pydantic đã serialize, owner token hash, revision và thời điểm hết hạn. Mặc định retention 7 ngày. |
| `scam_requests` | Idempotency, fingerprint, kết quả và status. Hỗ trợ phục hồi lượt và chống ghi đè. |
| `scam_counters`, `llm_usage` | Hạn mức và ledger reserve/settle. Giữ số liệu sử dụng để tránh reset ngân sách. |
| RAM backend | Bounded interactive cache/queue, draft SSE, memory rate limit. Mock Partner dùng thêm ledger attempt giới hạn 4.096 mục chưa hết hạn, TTL một giờ, phạm vi một worker. |
| Browser storage | Chủ yếu metadata và owner token của hai lịch sử tách riêng ở local. Lượt không AI lưu biên nhận browser-only. Token gắn browser profile, chưa có đăng nhập đồng bộ đa thiết bị. |

User API xóa transcript, phiên và request replay liên quan; usage được bỏ liên kết session, còn counters được giữ. Backend có maintenance purge phiên hết hạn. Cờ `partner_consent=false` ở demo hạn chế phần `intelligence` trả về. UI demo gửi `consent=true` khi mở hỗ trợ, đây là technical flag. Đối tác phải xác định và quản lý consent người dùng theo bối cảnh của họ.

[API contract](docs/api/API_CONTRACT.md) · [Storage](pipelines/scammind/storage.py) · [Security model](docs/security/SECURITY_MODEL.md)

## 8. Thông số runtime và hiệu năng

Thông số dưới đây là cấu hình local đọc tại thời điểm rà soát. Nhìn latency cần xác định môi trường, số lượt và mốc bắt đầu đo.

| Nhóm | Giá trị/thiết kế đang dùng |
| --- | --- |
| Provider | `deepseek-flash` tại origin DeepSeek chính thức, key có cấu hình, JointTurn mặc định. |
| Tối đa inference | 6 provider requests toàn hệ thống theo ledger, gateway semaphore và pool. Giới hạn 3 attempts/lượt bao quát sequential/retry. |
| Timeout | Provider 35 s, turn 85 s, HTTP 110 s, lease 120 s, SQL 5 s. |
| Context | 64.000 ký tự cho mỗi text field ở turn. JSON message gửi provider bị chặn trên 256 KiB serialized UTF-8. HTTP body tối đa 512 KiB. Config có `llm_max_input_tokens=6000`, gateway hiện thực thi cap theo bytes. |
| Queue/cache | 6 lượt chạy, 12 lượt chờ, queue wait 15 s; tối đa 96 phiên RAM/64 MiB, TTL 300 s, giữ hai kết quả gần nhất theo giới hạn cache. |
| Request rate và ngân sách | Mặc định local 60/phút theo visitor/session tại điểm tương ứng, 600/phút theo IP. 2.000 attempts hoặc 5 USD estimated/day theo config hiện tại. |
| Runtime | Local loopback một Uvicorn worker. Production snapshot dùng native systemd, Nginx HTTPS, tắt buffer SSE trên `/v1/`. SQL TLS verify-full. |
| Live test ledger | `LIVE_TEST_ENABLED=false` trong runtime hiện hành. Lượt audit dùng đường sản phẩm thông thường, đi qua ngân sách ngày và giữ sổ usage. |

Ledger có khóa SQL để kiểm soát chỗ inference đang dùng và ngân sách đồng thời. Khoản reserve theo byte bound để giảm khả năng vượt trần, sau đó reconcile bằng token usage khi upstream cung cấp. Con số ứng dụng là ước tính theo giá cấu hình, không phải hóa đơn. Model nhanh vẫn phải chờ request, SQL checkpoint, quota reserve, sinh JSON và validation. First text còn phụ thuộc việc model đặt `message` đầu JSON và sinh câu trọn vẹn qua safety filter.

[Settings](pipelines/scammind/config.py) · [Native service](infra/scammind.service) · [Nginx](infra/scammind.nginx.conf) · [Release workflow](docs/deployment/GIT_RELEASE_WORKFLOW.md)

## 9. Kết quả kiểm chứng thật trong đợt này

| Mục | Kết quả |
| --- | --- |
| Local `/health/ready` | HTTP 200, `database=ready`, `ai=ready`. |
| Public `/health/ready` | HTTP 200, `database=ready`, `ai=ready`. Kiểm read-only trong lượt này. |
| Local contract | 12 tình huống có Receiver Risk, OpenAPI có `payment-review` và `partner/entry`. |
| Public contract | 9 tình huống, OpenAPI có `partner/entry`. Chưa có `payment-review` và schema Receiver Risk mới. |
| Smoke local qua Simulator | `cold` trả `QUICK_SCREEN` trước. Nội dung thử về phí nhận việc, thúc ép và đề nghị giữ bí mật làm entry yêu cầu hỗ trợ. Tạo session qua Demo API và gửi một lượt chung qua Messages API. |
| Response thực tế | HTTP 202, có SSE `text` và `done`, không có lỗi. Core trả `PAUSE_AND_VERIFY`, `high`, `FULL_CONTEXT` và hướng dẫn kiểm chứng. `FULL_CONTEXT` ở đây là coverage của tình huống thử, không chứng minh độc lập. |
| Thời gian client nhìn thấy | **5,712 s** tới text đầu và **11,438 s** tới SSE cuối, đo từ trước POST message trên local. |
| Phân rã thời gian bên server | Joint stage **8,484 s**. Trong đó provider **6,750 s**, reserve SQL **1,703 s**. Đây là telemetry từ một lượt. |
| Bằng chứng billing ledger | Đúng **1** row `completed` cho `deepseek-flash`, **3.626 input tokens**, **1.409 output tokens**, **0,0027786 USD** estimated theo giá cấu hình. |
| Bằng chứng lưu | Status `persistence=saved`, SQL có session revision 1. Đã xóa đúng phiên synthetic vừa tạo bằng owner API, kiểm lại SQL và giữ accounting. |

Lượt thử đi từ demo partner input đến Core, provider thật và durable storage. Test lịch sử riêng và hiển thị JSON legacy đã thực hiện trước đó trên local có một phần browser fixture. Báo cáo public cũ ghi bốn provider attempts thật, trong đó có Personal UI và tình huống partner block. Không dùng kết quả các snapshot khác để gán độ trễ hoặc mức độ chính xác cho bản hiện tại. [Đợt deploy trước](docs/validation/VPS_DEPLOYMENT_2026-11-30.md) · [Audit luồng giao dịch](docs/validation/TRANSACTION_FLOW_AUDIT.md)

## 10. Mức độ phù hợp với định hướng ban đầu

| Yêu cầu định hướng | Đánh giá | Bằng chứng và giới hạn |
| --- | --- | --- |
| B2B2C với USP phòng vệ nhận thức thích ứng | **Khớp** | Prompt/engine ưu tiên giải thích, câu hỏi có ích và kiểm chứng độc lập. REST API phục vụ đề xuất tích hợp qua backend đối tác. |
| Tách Mock Partner, Integration API và Core | **Khớp phần lớn** | Conditional Demo Adapter và hai bề mặt dùng một Engine. Bản demo có status chi tiết hơn partner contract thật. |
| Chỉ mock trách nhiệm của đối tác trong runtime demo | **Khớp** | Fixture dùng cho account, balance, recipient/transaction risk, policy và payment outcome. Runtime không chọn fake LLM. SQL và AI chạy thật trong smoke. |
| Chặn bắt buộc không bị gỡ qua AI | **Khớp theo code** | Mock status được server kiểm trước. Policy thêm thông báo khi partner hard block. Core không sở hữu thao tác chuyển tiền. |
| Giảm ma sát, hỏi vừa đủ | **Khớp về thiết kế** | Fast path, optional screening, one material question, abstention và staged intervention. Chưa có nghiên cứu người dùng để đo mức ma sát thực tế. |
| Không gửi hidden scenario truth cho model | **Khớp theo data flow** | Engine nhận transaction, partner context và evidence đã lưu. Role, tên scenario, option và tình tiết chưa được chia sẻ không xuất hiện trong request envelope. |
| Có thể bỏ Mock Partner để tích hợp thật | **Khớp ở boundary, cần hoàn thiện quy trình** | Các route thật tách riêng. Còn thiếu lifecycle cập nhật partner context và các năng lực tenancy/authorization cần cho partner rollout. |
| Hiệu quả nghiên cứu và chất lượng demo ổn định | **Mới có bằng chứng chức năng nhỏ** | Smoke xác minh một trường hợp. Không có kết quả về false positives/negatives, fidelity của cảnh báo, mức giảm thiệt hại hoặc adoption. |

## 11. Phát hiện và khoảng trống ưu tiên

| Ưu tiên | Phát hiện dựa trên code hoặc quan sát | Hệ quả đối với demo hoặc tích hợp |
| --- | --- | --- |
| Cao nếu demo public | Live public đang phục vụ 9 mẫu và contract cũ. Local là bản 12 mẫu với rà soát theo bốn cấp quyền và lịch sử riêng. | Tài liệu demo và thiết bị trình chiếu phải dùng đúng revision. OpenAPI là cách kiểm nhanh nhánh đang chạy. |
| Cao trước tích hợp | `X-Partner-Key` là một shared key. Owner token bảo vệ phiên nhưng chưa có tenant ID, key lifecycle, delegated authorization hoặc consent audit riêng cho từng đối tác. | Có boundary tối thiểu để tích hợp thử. Chưa đủ để cô lập nhiều tổ chức tài chính. |
| Cao trước tích hợp | `PartnerContext.payment_status` thật còn `allowed/warning/blocked`, mặc định `allowed`. Demo có `review_required/temporarily_held` và các trạng thái receiver/transaction riêng, rồi ánh xạ về Core. `partner/entry` có thể yêu cầu AI đối với warning/mandatory, còn demo hiển thị quy trình ví và để người dùng chủ động xin hỗ trợ. | Có chênh lệch hành vi giữa mô phỏng và adapter thật. Contract cần diễn đạt được trạng thái thiếu thông tin, tạm giữ, rà soát, và ai phải làm bước kế tiếp. |
| Cao trước tích hợp | Phiên giữ snapshot `PartnerContext` lúc khởi tạo. Mock Partner có thể cập nhật trạng thái attempt sau rà soát. Partner API chưa có event/version update cho session đang mở. | UI demo đọc trạng thái mới của ví, còn Core có thể vẫn thấy cảnh báo ban đầu nếu hỏi tiếp. Cần xác định lifecycle thật trước khi gắn vào partner flow. |
| Trung bình | Test `test_joint_turn_uses_one_call_and_keeps_mandatory_policy` kỳ vọng `PAUSE_AND_VERIFY` khi chỉ có `mandatory_warning`. Policy v2 hiện trả `RECOMMEND_VERIFICATION` khi chưa có tín hiệu grounded; SSE có thể đã đưa lời nhắc tạm dừng. | Test và policy đang bất đồng. Cần định nghĩa rõ UX cho cảnh báo bắt buộc ở cả draft và final giữ nguyên quyền của đối tác. |
| Trung bình | Grounding khớp ID và substring, canonicalize khác hoa/thường. `Finding.type` là chuỗi và model quyết định label. Guardrails chủ yếu là regex cùng rule reconciliation. | Ngữ cảnh phủ định, lời kể gián tiếp hoặc trích dẫn đúng nhưng gán loại sai vẫn có thể làm sai quyết định. Không thể xem exact excerpts là kiểm chứng ngữ nghĩa. |
| Trung bình | Engine tích lũy evidence toàn phiên; prompt yêu cầu bỏ kết luận của giao dịch cũ khi người dùng đổi chủ đề, engine chưa tách các incident trong cùng phiên. | Với chuỗi dài, tín hiệu của các tình huống khác nhau có thể bị gộp, đồng thời làm input dài và chậm. |
| Trung bình | Không có durable job queue. UI trả 202 và draft trong khi final persistence chạy sau. Mock Partner giữ attempt trong RAM. | Restart làm attempt cũ cần mở lại. Force kill có thể làm gián đoạn lượt chưa ghi. Thiết kế phù hợp native một worker của demo, cần thêm bằng chứng recovery nếu mở rộng. |
| Trung bình | Redaction theo mẫu, owner token ở browser storage và hồ sơ trình duyệt có thể được chia sẻ. Demo CTA dùng technical consent. | Cần privacy review trước beta chính thức. Dữ liệu nhạy cảm theo cách viết ngoài regex có thể lọt, và người dùng chung browser profile có thể mở cùng lịch sử. |
| Thấp đến trung bình | Route assembly và Simulator state/DOM renderer là các file lớn. Tài liệu theo milestone lẫn hiện trạng. Chưa có enforcement toàn ma trận package. | Cấu trúc đủ rõ để bảo trì hiện tại. Khi tăng số adapter hoặc trạng thái, nên giữ lớp vận hành riêng khỏi component và cập nhật nguồn tài liệu hiện trạng theo revision. |

Audit phát hiện ba lỗi trong lượt kiểm thử hẹp đầu tiên. Hai lỗi đến từ cùng thay đổi chữ ký `InteractiveSessions.submit` ở đợt lịch sử ví. Đã cập nhật các call site trong `tests/test_vps_runtime.py` để dùng chữ ký hiện tại. Kỳ vọng mandatory policy còn lại đã có trong HEAD và được giữ để phản ánh bất đồng với policy v2.

**Kết quả chạy cuối.** 39/40 test đạt ở `test_package_boundaries`, `test_interactive`, `test_streaming`, `test_fast_turn`, `test_vps_runtime` và `test_product_hardening`. Test không đạt là `test_joint_turn_uses_one_call_and_keeps_mandatory_policy`. Ruff kiểm source product và file test liên quan đạt. Kiểm định dạng Ruff đạt 22 file. ESLint cho `apps/web` và `git diff --check` đạt.

## 12. Vai trò của các paper và phạm vi đánh giá

| Nguồn | Thứ được đưa vào tư duy sản phẩm | Phạm vi runtime |
| --- | --- | --- |
| CASE | Tách hội thoại an toàn và extraction/analysis có cấu trúc | Product adaptation bằng hai vai trò trong JointTurn. CASE offline giữ riêng. |
| SCRIPTMIND | Mô tả dấu hiệu và crime script dưới dạng giả thuyết, gợi mở nhận thức | Prompt-based. Không sử dụng checkpoint huấn luyện gốc. |
| PreScam | Nhận thức về diễn tiến sớm, trạng thái `insufficient_context` | Progression hypothesis, không có calibrated prediction probability trong sản phẩm. |
| Multi-Level Alignment | Phản tư và tín hiệu giao tiếp theo nhiều mức | Qualitative guidance. Các metric gốc chạy ở research offline. |
| Combating APP Scams | Dừng và tự xác minh trước thanh toán, giảm ma sát | Domain documentation và thiết kế intervention. |
| FraudRecon | Tách nhiệm vụ và taxonomy một phần, gắn bằng chứng | Design reference cho structured fields, không chạy pipeline dựng hội thoại. |

Các chiến lược như active reflection, consider the opposite, perspective-taking và cognitive pause có provenance `EXTENSION`. Một số thể hiện bằng rule/reconciliation, một số là hướng dẫn model. Chưa có thang đo chuẩn hóa để so sánh hiệu quả demo với kết quả thực nghiệm của các paper. [Research integration matrix](docs/research/RESEARCH_INTEGRATION_MATRIX.md) · [Đề xuất đánh giá phòng vệ nhận thức](docs/research/COGNITIVE_DEFENSE_EVALUATION.md)

## 13. Câu hỏi giao cho AI độc lập đánh giá

1. Với dữ liệu và nhánh hiện có, điểm đặc trưng của ScamMind là **phòng vệ nhận thức** hay chủ yếu vẫn là cảnh báo chung? Hãy dùng các dấu hiệu đo được từ phần code và demo.
2. Quyền của ví qua nhãn người nhận, rủi ro giao dịch và trạng thái thanh toán được thể hiện đủ rõ chưa? Tìm trường hợp partner API thật và demo đưa người dùng qua các bước khác nhau.
3. Hãy kiểm ba nhóm tình huống đối nghịch gồm giao dịch thông thường, thiếu ngữ cảnh nhưng chưa có dấu hiệu và đã có bằng chứng thao túng. Xác định khi nào cần hỏi, khi nào cần ngừng hỏi và đưa hướng dẫn ngay.
4. Grounding kiểu exact quote có đủ để biện minh cho từng khuyến nghị không? Đề xuất tiêu chí đánh giá cả nguồn, nhãn tín hiệu và cách diễn giải phủ định.
5. Trong điều kiện một worker và SQL từ xa, phân biệt độ trễ lấy text đầu, độ trễ hoàn tất và dữ liệu thực sự lưu. Xác định yêu cầu cần đo thêm trước khi đặt SLO.
6. Nếu gắn vào đối tác đầu tiên, phần nào cần xem lại đầu tiên về trạng thái giao dịch, consent, quyền truy cập và lỗi dịch vụ?
7. Viết điểm phù hợp, lệch định hướng và thiếu bằng chứng thành ba nhóm có trích mục trong tài liệu. Giữ riêng khả năng chạy thật, độ an toàn vận hành và hiệu quả giúp người dùng tự kiểm chứng.

## 14. Dấu vết rà soát và trạng thái

- Mã sản phẩm đang chạy đã được kiểm từ input, SSE đến SQL và provider. Không thay cấu hình, model, deploy hay release trong lượt audit. Thay đổi code duy nhất trong lượt rà soát là đồng bộ call site kiểm thử ở `tests/test_vps_runtime.py`.
- Không chạy load test, benchmark lớn, training hoặc đánh giá người dùng trong lượt này. Kết quả **một** inference có bằng chứng từ SQL ledger, không phải benchmark hiệu quả.
- Việc dọn lịch sử cũ trên database dùng chung là yêu cầu riêng còn chờ phạm vi. Lượt audit chỉ xóa phiên synthetic do chính phép thử tạo.
- Điểm đọc vào mã nhanh nhất là [API composition root](apps/api/main.py), [Engine](pipelines/scammind/engine.py), [Policy](pipelines/scammind/policy.py), [Mock Partner](apps/api/mock_partner.py), [Simulator](apps/web/simulator.js) và [contract](docs/api/API_CONTRACT.md).
