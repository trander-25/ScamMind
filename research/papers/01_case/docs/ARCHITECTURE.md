# Architecture — nguồn công bố và bản tái hiện

## Architecture paper: EXPLICIT

Theo §IV-A pp.2–3 và Fig.1–2, user fraud report khởi động interview; Input Safety Filter và
Generator song song nhận history/input. Decision Logic chọn output. Terminated transcript lưu
trước batch extraction; structured intelligence vào dedicated store cho human/automated systems.

```mermaid
flowchart LR
  User[User report + history] --> Generator[Generator LLM]
  User --> Filter[Input Safety Filter LLM]
  Generator --> Decision[Decision Logic]
  Filter --> Decision
  Decision --> Reply[Termination / Canned / Generated]
  Reply --> Transcript[Stored transcript]
  Transcript --> Batch[Asynchronous batch Information Extractor]
  Batch --> Intelligence[Structured intelligence store]
  Intelligence --> Review[Human review]
  Intelligence --> Risk[Existing ML risk/enforcement]
```

Paper không công bố code cho transport, storage transactions, queue/retry hoặc risk models.
Sơ đồ không xác nhận Redis/Celery hay direct per-turn enforcement.

## Architecture repository: EXTENSION/INFERRED

```mermaid
flowchart TD
  Demo[Offline composition root] --> Config[YAML + PromptLibrary]
  Demo --> Agent[ConversationalAgent]
  Agent --> G[Generator: shared LLMProvider]
  Agent --> S[SafetyFilter: shared LLMProvider]
  Agent --> D[DecisionLogic deterministic]
  Agent --> Store[SessionRepository: InMemoryCaseStore]
  Demo --> Pump[CasePipeline.process_pending]
  Pump --> Store
  Pump --> E[InformationExtractor: shared LLMProvider]
  E --> Schema[CASE published-subset validation]
  Pump --> IS[IntelligenceStore: InMemoryCaseStore]
  IS --> Export[JSON export only]
```

Generator/Safety/Extraction protocols là seam thay component; SessionRepository/IntelligenceStore
thay backend. Concrete wrappers chỉ phụ thuộc shared contracts/provider protocol và schema cục
bộ. Không import research khác, apps, product hoặc capabilities. Một in-memory class triển khai
hai storage interfaces nhưng transcript/intelligence là logical stores khác nhau.

```mermaid
sequenceDiagram
  participant C as Caller
  participant A as ConversationalAgent
  participant G as Generator
  participant S as SafetyFilter
  participant R as SessionRepository
  participant P as Async batch pump
  participant E as Extractor
  participant I as IntelligenceStore
  C->>A: submit(session_id, user_text)
  A->>R: read immutable session under session lock
  par Per-turn tasks
    A->>G: history with user input
  and
    A->>S: same history, no generated output
  end
  A->>A: deterministic branch, hide unsafe/generated marker
  A->>R: save actual response; if closed, transcript becomes pending
  A-->>C: TurnDecision
  C->>P: process_pending (separate explicit await)
  P->>R: bounded pending snapshot
  P->>E: transcript + schema + ICL
  E-->>P: validated CASE subset
  P->>I: upsert IntelligenceRecord by session_id
  P->>R: mark processed
```

## Real-time/error boundaries

Per-session lock tránh concurrent submits mất update. Explicit stop signal không gọi providers;
natural-language stop detection vẫn phụ thuộc Generator, chưa được semantic evaluation.
Provider failures được thu ở turn boundary, không trả success giả: missing safety hoặc invalid
generator dẫn service-error termination. Unsafe flag ưu tiên raw generated text; unsafe canned
có thể tiếp tục session. Max-turn cap là project safeguard, không là CASE paper setting.
Không có independent output moderator hay bản tái hiện base Gemini safeguards.

## Asynchronous/error boundaries

`process_pending` không chạy trong submit, không có fire-and-forget tasks. Caller/CLI chủ động
await một batch, trong batch dùng AsyncIO để xử lý bounded transcript set. Pump lock ngăn hai
batch đồng thời trên cùng pipeline instance; một transcript lỗi ghi ProcessingFailure với loại
lỗi, không raw exception/PII, vẫn pending để caller retry chủ đích. Không retry loop tự động.
Intelligence save trước mark_processed; backend failure có thể dẫn at-least-once regeneration,
không cam kết exactly-once hoặc distributed recovery. In-memory mất dữ liệu khi process dừng;
chỉ demonstration/research, không production reliability.

## Downstream và mở rộng

Export envelope giữ CASE fields riêng với provenance/technical ID. Không gọi payments, block
accounts, tính internal risk hoặc chỉnh product pipeline. Schema khác cần adapter vào/out từ
CASE contract, ghi incompatibilities; worker/storage/provider khác inject qua protocols.
Không promotion shared capability cho tới khi có evaluation và ADR theo quy tắc repository.
