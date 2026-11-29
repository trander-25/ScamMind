# Data flow

```mermaid
sequenceDiagram
  participant CLI
  participant Loader
  participant CSIT
  participant Fake as Shared FakeLLMProvider
  participant Parser
  participant Eval
  CLI->>Loader: neutral fixture + offline config
  Loader-->>CLI: InstructionSample / GroundTruth
  CLI->>CSIT: TaskInput(shared Conversation, optional scenario)
  CSIT->>Fake: ModelRequest(system prompt, context JSON)
  Fake-->>CSIT: fixed target JSON
  CSIT->>Parser: raw output
  Parser-->>CLI: ParseOutcome(canonical prediction or error)
  CLI->>Fake: judge request via ProviderJudge
  Fake-->>CLI: scripted scalar
  CLI->>Eval: ID-aligned predictions + GT
  Eval-->>CLI: MOCK_RESULT + denominator details
```

Không inference thật. Fake responses lấy từ hai fixture targets để kiểm plumbing; perfect fixture
accuracy là hệ quả kiểm soát response, không scientific evaluation. Judgescore .5/.75 cũng vậy.
Runtime là async provider call; không stream microphone, distributed queue hoặc background task.

Native full splits tương lai: ignored `data/raw/scriptmind/csid/task_SA_*.json` → load_split →
canonical InstructionSample trong memory → evaluate-saved với JSON object keyed sample ID.
Không join CSV positional khi source đã bỏ conv_id. Generated private outputs để ignored
results/reproduced, không ghi đè results/reported. Các CLI đọc raw chỉ in aggregate counts.

SBS path riêng: AnnotatedUtterance(case_id, position, scenario, intent) → catalog validation →
ordered case sequences → observed transitions → either explicit-SD SR hoặc assumption-labeled
independence report. Không trộn các case, không tự align FII fragment annotations.

CSED path riêng: CognitiveProtocol YAML → anonymous participant/stage records → descriptive
cells → standard tests nếu complete/balanced. Không auto-fill missing ratings, không bootstrap
hoặc chuyển main+preliminary thành main. Report cần result_origin của input.
