# Component reference

Mỗi mục phân biệt trách nhiệm paper với project adapter. Các paths tính từ package root;
public infrastructure là shared `LLMProvider`, không có provider vendor riêng trong paper.

## ConversationalAgent

**Purpose/input/output:** điều phối interview, `start(session_id, data_origin)` và
`submit(session_id, text, stop_requested=False)` trả TurnDecision. Session/history không là
model; agent không có prompt hoặc model riêng ngoài các components được inject.

**Logic/config:** thêm user message vào immutable Conversation snapshot; cùng snapshot đi tới
Generator/Safety bằng gather, rồi DecisionLogic chọn response. Chỉ actual assistant output
được ghi history. Save closed session đồng thời làm transcript pending trong in-memory backend.
Max user turns từ session config; explicit stop signal bypass hai model.

**Failures/safety:** closed session reject; duplicate session ID reject tại store; component
exceptions ghi loại lỗi (không raw text), safety missing fail closed. Cancellation không bị nuốt
thành success. Per-session lock trên một agent instance; không distributed lock, không timeout.
**Source:** R01/R02/R04/R07, §IV-A/C p.2, Fig.2 p.3; state/locks/stop API X03.
**File:** `src/case_reproduction/conversational_agent/agent.py`.
**Reuse:** interview orchestration candidate; stop semantics và downstream mục tiêu cần đánh giá lại.

## Generator

**Input/output/model:** Conversation → text response, production reference Gemini 2.0 Flash;
runtime FakeLLMProvider qua LLMProvider. Shared ModelConfiguration đến từ YAML.
**Prompt:** `prompts/generator.md`, version/metadata ở manifest; role/guidelines/success và
synthetic domain example. Chỉ system template chứa trusted rules; role/content narrative là
JSON trong user message, không serialize session/account/transaction metadata.

**Logic/failure:** gọi async generate; raw output giao DecisionLogic, không tự chọn unsafe
policy. Provider exception được agent xử lý; marker parsing tập trung tại DecisionLogic.
Không có guarantee generated text semantically safe khi fake pass. **Source:** §IV-B/C p.2,
R03/R11; prompt text/token X01/U01. **File:** `conversational_agent/generator.py` và `requests.py`.
**Reuse:** question generation adapter, cần thay prompt/examples để sang pre-transaction context.

## SafetyFilter

**Input/output/model:** cùng Conversation như Generator → SafetyAssessment; không nhận
Generator text. Gemini 2.0 Flash reference, fake runtime. **Prompt/config:** `safety_filter.md`,
manifest version, model config riêng. JSON Schema đưa vào system prompt và provider validation.
**Logic:** independent structured input classifier, project labels SAFE/HIGH_SEVERITY/CONTEXTUAL.

**Failure/safety:** malformed JSON/unknown verdict → ValidationError → component-error
termination, không bypass thành safe. Không có complete Google policies, base model safeguard
hoặc output moderation. **Source:** §IV-D pp.2–3/§V-B p.4, R05; labels/prompt X01/X05.
**File:** `conversational_agent/safety_filter.py`. **Reuse:** input-safety adapter candidate;
taxonomy/rubric cần domain calibration, không xem đây là safety service production.

## DecisionLogic

**Input/output:** generated text hoặc failure, safety hoặc failure, explicit stop/cap flags →
TurnDecision. Không dùng model/prompt. SessionSettings cấu hình token, canned/error/termination.
**Processing:** stop trước; missing safety fail closed; unsafe trả canned (cap có thể đóng);
safe tới cap thì termination; blank/missing gen hoặc marker ở giữa trả error; trailing single
marker dẫn fixed termination response; safe valid text được dùng. Text trước trailing marker
bị bỏ theo project fixed-termination choice.

**Safety/failure:** unsafe generated content không hiển thị/lưu vào assistant transcript;
unknown safety không được xem safe. Chưa có content-validity classifier cho chữ có vẻ hợp lệ
nhưng vi phạm semantics; đây là giới hạn không được che giấu. **Source:** Fig.2 p.3 R06,
precise precedence/validity/cap/canned strings X02. **File:** `conversational_agent/decision_logic.py`.
**Reuse:** deterministic control strategy dễ test, cần policy cụ thể khi chuyển domain.

## PromptLibrary và configuration

**Input/output:** manifest/YAML/source assets → typed settings và rendered system text.
Không có model. Required version phải khớp, template variables phải đúng, file nằm trong prompt
directory. Assets preload lúc compose, không synchronous disk reads mỗi async turn.
**Failure:** malformed config, unknown fields, nonfake provider ở offline mode hoặc version mismatch
raise trước chạy. Không có env secrets/auto replacement/model routing.
**Source:** prompt architecture §IV-C/E; loader/manifest/settings là X01/X03.
**Files:** `configuration.py`, `prompts.py`, `configs`, `prompts/manifest.yaml`.
**Reuse:** candidate cho file-based assets; chưa promote shared framework.

## InformationExtractor và validation

**Input/output/model:** completed ConversationTranscript → CaseIntelligence. Gemini 2.0 Flash
reference; injectable provider runtime fake. **Prompt:** schema-guided ICL, `information_extractor.md`
và hai synthetic examples, không Google golden dataset. Shared request adapter chỉ gửi narrative.
**Processing:** schema JSON + examples trong trusted system context; full transcript JSON ở user
role; provider generate_structured validates subset; optional word cap validate sau parse.

**Failures/safety:** invalid JSON/required field/cross-field/word cap fail; không repair,
invent default fields hoặc drop unknown output. No uncertainty field trong subset nghĩa là
không đủ evidence có thể cần failure/manual review thay vì tự diễn giải False. Word cap null
mặc định vì paper không nêu giá trị. **Source:** §IV-E p.3/Table I p.4/Fig.3 p.5, R08/R09;
prompt/examples/conventions X01/X05. **Files:** `information_extractor/extractor.py`, `validation.py`,
`schemas.py`. **Reuse:** extraction strategy candidate; giữ CASE schema riêng, adapter schema
mới phải nói field loss/mapping.

## InMemoryCaseStore

**Input/output:** sessions, transcripts, failure records và intelligence theo technical ID;
implements SessionRepository + IntelligenceStore. Không model/prompt. **Config:** memory backend.
Session save finalizes transcript snapshot, pending bỏ processed IDs; intelligence upsert theo
transcript_id. Failed transcript vẫn pending. Không raw exception logs hoặc risk decision.

**Failures/limits:** unknown ID raise; duplicate start/closed mutation reject. Process restart
mất data; atomic save chỉ do không có await giữa memory writes trên một event loop. Không
retention/encryption/DB transaction/distributed ownership. **Source:** stored transcript + dedicated
data store §IV-A, storage implementation X03/X04. **File:** `storage.py`. **Reuse:** test double
và research backend, không production store.

## CasePipeline và downstream export

**Input/output:** explicit `process_pending()` → tuple ProcessingOutcome. Inject session store,
extractor, intelligence store; batch size từ config. Không model riêng, không extraction trong
submit. Batch gather bounded snapshot; save record rồi mark processed; errors record/surface failed.
Pump lock bảo vệ một pipeline instance, retry gọi lại chủ đích. Không exactly-once/durable queue.
**Source:** §IV-A/F R01/R10; retry/concurrency mechanism X04. **Files:** `pipeline.py`,
`storage.py:export_intelligence`. Export JSON không gọi payment/enforcement; internal fraud
algorithm chưa công bố, U04. **Reuse:** batch extraction seam, chưa promote orchestration chung.

## ClassificationEvaluator

**Input/output:** labeled examples + validated predictions/missing → provenance-tagged report;
không LLM/human rater giả. Exact-match metric interface có hai implementations được cấu hình bằng
field; invalid/missing giữ denominator. **Source:** classification task §V-D; exact formula/error
conventions X06. **File:** `evaluation.py`. Human/autorater metrics documented only. Reuse có thể
ở layer evaluation sau khi task/labels/protocol ổn định, không trong product pipeline.
