# Architecture và component boundaries

## Original research flow

§3–6/F/H: raw report → multi-round extractor → kill-chain structuralization → reflection → dataset →
Task1 proximity / Task2 action forecasting → technical evaluation. Human QC đánh giá chất lượng
dataset/judge; không là runtime agent. Không có payment enforcement architecture trong paper.

## Local executable flow

```mermaid
flowchart TD
  Raw[Ignored raw assets] --> Local[ingestion: local readers/adapters]
  Local --> Privacy[redaction then human-review requirement]
  Fixture[Neutral synthetic fixture] --> Input[ScamReport]
  Privacy --> Input
  Input --> Extract[JsonProvider: extraction]
  Extract --> Structure[PaperStructure]
  Structure --> Reflect[Reflection with original report]
  Reflect --> Audit[Before/after hashes and deterministic checks]
  Audit --> Chain[Normalized ScamKillChain + EvidenceReference]
  Chain --> Prefix[Observed prefix only]
  Prefix --> Risk[Termination adapter]
  Prefix --> Boundary[Distinct boundary classifier interface]
  Chain --> Forecast[Observed-round defensive hypotheses]
  Stored[Saved predictions and annotations] --> Eval[Offline metrics/mock judge]
  Config[YAML/reference profiles] --> Plan[Model factories/training dry-run]
```

Provider injection tái dùng shared LLMProvider/FakeLLMProvider và ModelConfiguration/Request.
JsonProvider preload prompt files ở constructor, không vendor clients hoặc import upstream.
CLI là composition root; neutral fixture mặc định, source prompts/configs là checkout assets.

| Module | Input → output / trách nhiệm | Dependencies / trạng thái |
| --- | --- | --- |
| schemas.py |Native, paper, normalized, prefix, defensive contracts |Pydantic/shared contracts; runtime validation |
| taxonomy.py |PsyScam names → explicit PT mapping |Paper-local; unknown label rejects |
| ingestion.py |CSV/JSON/JSONL/directories → records/native/BBB/Psy/SMS |Stdlib; optional HF local disk adapter, không Hub loader |
| privacy.py |Raw report → automated redacted working copy |Regex is partial; human review gate trước model/export |
| evidence.py |Working report + exact quotes → spans/checks/chain |Shared EvidenceReference; summaries/PT correctness chưa verified |
| llm.py |Defensive prompt + payload → typed response |Injected provider; strict single JSON/RESULT parsing |
| pipeline.py |ScamReport → PipelineResult/reflection audit |Invalid candidate có thể giữ original hợp lệ; no improvement claim |
| prefixes.py |Native records → source-profile prefixes/split |No outcome/future action in model text; sorted-ID split local deviation |
| models.py |ObservedPrefix → termination score via backend |Executable adapters/classical fitting function; chưa trained |
| neural.py |ModelPlan + prepared tensors/local checkpoint → classifier |Lazy optional Torch/Transformers; factories/scaffold chưa runtime verified |
| boundary.py |Chronological likelihood scores → first crossing |Separate objective, configurable threshold; insufficient states |
| forecasting.py |Observed rounds → bounded defensive hypotheses |EXTENSION rules, no future action/dialogue generation |
| evaluation.py |Saved scores/hit vectors/annotations → metrics |Optional sklearn, optional ROUGE-L; BERTScore saved-score contract |
| resources.py |Pinned download specification → verified asset |Explicit HTTPS/curl, checksum/size/path guards, no overwrite |
| training/configuration/cli |Plans/configuration/commands → validation/report |Default fake; no automatic fitting/model download |

## Dependency graph và handling lỗi

Paper imports shared contracts/providers và chính nó; không CASE/SCRIPTMIND/apps/pipelines.
Core chỉ Pydantic/PyYAML/stdlib. Optional sklearn extra cho standard metrics/classical models;
Torch/Transformers/text-metric requirements tách khỏi default. Không promoted capability.

IO/invalid native schema ném lỗi cho caller, CLI chỉ in error class. Invalid LLM output là trạng thái
riêng, không chuyển thành NO/score0. Provider failure không được gọi là model prediction. Exact
span validation chặn hallucinated quotations, nhưng không chứng minh semantic attribution hoặc
timeline thật. Regex privacy check không thay manual review. Real assets chưa đi qua LLM pipeline.

## Export/integration boundary

Native→composite adapter giữ tên gốc và mapping khác nhau; normalized chain mang provenance và
evidence references, không chép lại toàn bộ narrative. Public defensive output chỉ categories,
PT hypotheses, source refs, verification requirements và bounded recommendation IDs. Không raw
future speech, payment authorization, auto-block hoặc kết luận về tâm lý người dùng.
Cross-paper integration chỉ được phân tích trong [integration](integration.md).
