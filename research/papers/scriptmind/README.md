# SCRIPTMIND research module

Independent offline reproduction, distribution `scammind-research-scriptmind`, import
`scriptmind_reproduction`. Đã đọc bản **EACL 2026 final, pp.11–38**, toàn bộ Appendix A–H,
và sáu source files của pinned official repo. Không phải production ScamMind hoặc mô hình đã benchmark.

## Chạy tại repository root

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli mock-demo
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli training-dry-run
uv run --locked --package scammind-research-scriptmind --extra statistics pytest research/papers/scriptmind/tests
```

Demo dùng hai **neutral synthetic structural fixtures** và shared FakeLLMProvider cho CSIT/judge;
scores cố định chỉ kiểm plumbing, không hiệu quả detection/cognition. Defensive output chỉ có
research label/rationale, reviewed context refs và verification-required; không next_utterance,
payment authority hoặc cross-paper orchestration. Không key, GPU, model weights hoặc API thật.

## Asset status và giới hạn

- ScriptMind main SHA `9c8e860e7f447a1b521700c03204153222ba689b`, date 2025-11-12.
  Snapshot read-only `artifacts/upstream/scriptmind` đã Git-ignore; **no LICENSE found**, không vendored code.
- Law&Order SHA `3177abaa39d624227c01720134ba7fe57ce63d82`, date 2025-10-14:
  chỉ README và 3 English sample files liên quan (3/8/3 records), không full policing benchmark.
- CSID Drive redirect sign-in, full task_SA splits **restricted/unavailable**. Không biết actual
  split counts/schema/case leakage; samples không được gọi là full CSID hoặc synthetic replacement.
- Dataset research/non-commercial; commercial/competition rights chưa xác minh. Không commit raw data.
- Training chỉ config/dry-run; original settings, SBS variance, participant data/weights còn thiếu.
  Xem [status/report](docs/IMPLEMENTATION_STATUS.md), [manifest](assets_manifest.yaml), [limits](docs/LIMITATIONS.md).

## Tài liệu theo nhiệm vụ

| Cần hiểu/sửa | Tài liệu |
| --- | --- |
| Bắt đầu / tiến độ | [AI onboarding](docs/AI_ONBOARDING.md), [plan](docs/IMPLEMENTATION_PLAN.md), [status](docs/IMPLEMENTATION_STATUS.md) |
| Hiểu paper, A–H | [Paper summary](docs/PAPER_SUMMARY.md), [problem](docs/RESEARCH_PROBLEM.md), [methodology](docs/METHODOLOGY.md) |
| Source vs paper vs data | [Source map](docs/SOURCE_CODE_MAP.md), [mapping](docs/PAPER_CODE_MAPPING.md), [discrepancies](docs/DISCREPANCIES.md) |
| Kiến trúc/contracts | [Architecture](docs/ARCHITECTURE.md), [data flow](docs/DATA_FLOW.md), [schema](docs/DATA_SCHEMA.md) |
| Data / SBS / statistics | [Dataset](docs/DATASET.md), [taxonomy](docs/TAXONOMY.md), [algorithms](docs/ALGORITHMS.md) |
| Providers / training / judging | [Prompts](docs/PROMPTS.md), [models](docs/MODEL_SELECTION.md), [training](docs/TRAINING.md), [evaluation](docs/EVALUATION.md) |
| Cognitive/UI/privacy | [CSED](docs/COGNITIVE_EVALUATION.md), [UI research](docs/UI_UX_RESEARCH.md), [ethics](docs/ETHICS_AND_PRIVACY.md) |
| Kết quả và mở rộng | [Reported results](docs/REPORTED_RESULTS.md), [insights](docs/SCAMMIND_INSIGHTS.md), [integration opportunities](docs/INTEGRATION_OPPORTUNITIES.md) |
| Tái chạy / lịch sử | [Reproducibility](docs/REPRODUCIBILITY.md), [changelog](docs/CHANGELOG.md), [sources](references/README.md) |

## Directory map và ownership

```text
scriptmind/
  assets_manifest.yaml, paper.yaml, AGENTS.md, pyproject.toml
  references/                 # citations/source/rights
  upstream/                   # manifests only; actual upstream snapshot ignored outside package
  docs/                       # Vietnamese technical knowledge and status
  configs/, prompts/, schemas/# declarative settings, paraphrases and generated schema snapshots
  src/scriptmind_reproduction/# data, parsing, inference, metrics, stats, CSED, dry-run, CLI
  data/fixtures/              # neutral small synthetic fixtures; original raw outside Git
  results/reported/           # published numbers; generated/mock results outside Git
  tests/                      # targeted offline tests
```

Research-native contracts/SBS belong here; shared package interfaces không đổi. Không import CASE,
apps, product pipelines hoặc đưa capability vào packages/capabilities chỉ vì module đã có code.
Prompts/configs là source assets truyền qua paths, chưa bundle wheel. Dependencies core chỉ
shared packages/Pydantic/PyYAML/stdlib. SciPy là optional `statistics` extra; training requirements
là optional separate environment specification, chưa lock/verify GPU stack. Không tạo root/lock mới.

Thêm implementation theo [AGENTS](AGENTS.md), đúng source/version, ghi assumptions và update docs.
Folder `scriptmind` dùng paper ID ổn định; không đổi tên/đánh số lại CASE hoặc APP domain files.
