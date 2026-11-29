# Architecture

## Original research architecture

Figure 2/§3 (pp.13–15) ghép data construction, CSIT learning/inference và technical/cognitive
evaluation. Appendix A mô tả cognitive-assistance UI. Paper không có agent coordinator hoặc
Google-style downstream enforcement như CASE.

```mermaid
flowchart LR
  Cases[Original annotated cases] --> SBS[SBS aligned intents]
  Cases --> CSID[CSID partial contexts and targets]
  SBS --> BSA[Behavior Sequence Analysis]
  CSID --> QLoRA[CSIT fine-tuning]
  QLoRA --> Outputs[Label / next utterance / intent]
  Outputs --> Tech[Classification and semantic evaluation]
  Outputs --> Selected[Selected accurate stimuli]
  Selected --> CSED[Three-group cognitive experiment]
```

## Implemented local architecture

```mermaid
flowchart TD
  Raw[Ignored raw assets] --> Reader[datasets.py read-only]
  Reader --> GT[Native / normalized schemas]
  Config[YAML / prompt files] --> CLI[CLI composition]
  Fixture[Neutral structural fixtures] --> CLI
  CLI --> CSIT[inference.py]
  CSIT --> Provider[Shared LLMProvider / FakeLLMProvider]
  Provider --> Parse[normalization.py strict parsing]
  Parse --> Metrics[evaluation.py stored-ID metrics]
  GT --> Metrics
  Parse --> Export[DefensiveAssessment]
  Export --> Refs[Shared EvidenceReference]
  CLI --> Judge[ProviderJudge scripted scores]
  Ann[Validated intent annotations] --> Stats[statistics.py / cognitive.py]
  Paper[Paper training settings] --> Dry[training.py config dry-run]
```

Python distribution dépend shared contracts/providers; shared packages không import ngược research.
`cli.py` là composition root; algorithms nhận typed data/provider qua injection. No import CASE,
apps hoặc product pipeline. Không đưa native models vào shared contracts. Prompt paths/config
paths truyền vào instance; không cache API client hay chạy training lúc import.

| File | Trách nhiệm, input → output | Dependency / lỗi |
| --- | --- | --- |
| schemas.py | native/normalized/research/defensive/participant contracts | Pydantic/shared Conversation; validation error |
| datasets.py | JSON records → typed samples và aggregate integrity | stdlib/schema; IO/JSON/schema errors |
| normalization.py | raw text → parsed object → Prediction hoặc error | schema; unknown label/ambiguous JSON fail closed |
| inference.py | TaskInput → shared ModelRequest → ParseOutcome | injected provider, prompt path; provider errors propagate |
| evaluation.py | ID-aligned GT/predictions hoặc judge pair → metrics/score | shared provider only for injected judge; invalid scalar rejects |
| statistics.py | annotations/paired vectors/groups → statistics | stdlib; SciPy lazy optional cho inferential tests |
| cognitive.py | validated study records → descriptives/ANOVA | stats/SciPy; incomplete/unbalanced data rejected |
| assets.py | download specification → checksum/status | urllib explicit command; path/size/hash/login guards |
| configuration.py | research YAML → fake-only runtime config | schema/PyYAML; no automatic provider switch |
| training.py | paper config → missing parameters/blockers | schema/PyYAML; no trainer execution |
| cli.py | explicit command → JSON aggregate report | compose modules; error type only, không raw input log |

Error boundaries: parser lỗi là một outcome được lưu vào metric denominator; provider/IO/config
lỗi dừng thao tác tương ứng, không “sửa” label thành benign. CLI in class lỗi và status; callers
không nên print validation inputs. Native raw fields được giữ để audit nội bộ; ParseOutcome raw
không serialize tự động. Parsed object cũng có thể nhạy cảm, chỉ dùng nội bộ.

Defensive boundary chỉ xuất label, rationale, **reviewed context** references. Reference chỉ xác
nhận message đã được xem, không chứng minh rationale được grounded. Chưa có verifier/calibration.
Không next_utterance ở output này, không quyền payment/enforcement, không khẳng định benign là safe.
Đây là ADAPTER độc lập, chưa kết nối sản phẩm hoặc orchestrate paper khác.
