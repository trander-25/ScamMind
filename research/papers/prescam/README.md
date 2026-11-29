# PreScam research package

Independent defensive reimplementation trong uv workspace hiện có. Import root
`prescam_reproduction`, distribution `scammind-research-prescam`. **PARTIALLY_IMPLEMENTED**:
offline pipeline/metrics có kiểm chứng cấu trúc; neural training/checkpoints và scientific
benchmark chưa chạy. Không có product pipeline hoặc generative scam continuation runtime.

## Chạy offline tại repository root

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli mock-demo
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli training-dry-run
uv run --locked --package scammind-research-prescam --extra classical pytest research/papers/prescam/tests -q
```

Demo dùng neutral synthetic markers và shared FakeLLMProvider cho extraction, structuralization,
reflection, termination score và stored-action judge. Mọi score là fixture, không efficacy result.
Default không cần key, GPU, Torch, Transformers hoặc model downloads. SciKit-learn là optional
`classical` extra cho metrics/baseline; neural/text-metric requirements chưa cài mặc định.

## Source và asset status

Primary reproduction source: supplied **arXiv v1, 25 pages**; toàn bộ nội dung và Appendix A–H
đã review. Publication đã xác nhận COLM 2026; conference PDF 28 pages được đối chiếu riêng.
Table 9 v1 là boundary sweep; Table 9 final là model pilot, boundary sweep chuyển thành Table 11.

| Asset thực tế | Count / version | Phạm vi |
| --- | --- | --- |
| Official PreScam snapshot |`8fcb4a870255de568f10e8b81a5f5bd132db525d`|Source inspection; không vendored code |
| Official demo |100 native records|Đã validate; không benchmark split |
| COLM supplemental JSON |**12,237 records**|Khác paper 11,573; metadata inventory, chưa full validation/processing |
| PsyScam D2 / taxonomy |730 records / 9 labels; commit `0e9f00409adf827749b32da68c7a1523a372d90a`|External related, không đổi tên thành PreScam |
| Vietnamese SMS |2,991 rows:2,193 legitimate/798 spam-or-scam|CC BY4.0 theo primary README; không progression annotations |

Raw assets ở root `data/raw/prescam`; snapshots ở `artifacts/upstream/{prescam,psyscam}`; đều
Git-ignore. Real narratives chưa privacy review, không gọi LLM hoặc xuất public. Hai upstream repos
không có LICENSE file; authors có intended-use restrictions, không mặc định redistribution grant.
Exact paper cohort/split IDs/boundary labels/trained checkpoints vẫn thiếu. Không tự lọc supplement
để ép count 11,573. Xem [resource registry](references/resources.yaml), [manifests](references/downloaded_assets.json).

## Định tuyến tài liệu

| Cần hiểu hoặc sửa | Đọc |
| --- | --- |
| Paper/requirements |[Summary](docs/paper_summary.md), [methodology](docs/methodology.md), [plan](docs/implementation_plan.md) |
| Components/dependencies |[Architecture](docs/architecture.md), [source mapping](docs/source_mapping.md) |
| Data/taxonomy/contracts |[Dataset](docs/dataset.md), [data sources](docs/data_sources.md), [taxonomy](docs/taxonomy.md), [schemas](docs/schemas.md) |
| Prompts/models/protocols |[Prompts](docs/prompts.md), [experiments](docs/experiments.md), [metrics](docs/metrics.md) |
| Results/limits |[Paper results](docs/paper_results.md), [limitations](docs/limitations.md), [status](docs/implementation_status.md) |
| Tiếp tục nghiên cứu |[Reproducibility](docs/reproducibility.md), [integration](docs/integration.md), [insights](docs/scammind_insights.md), [traceability](docs/traceability_matrix.md) |

## Directory ownership

```text
prescam/
  paper.yaml, AGENTS.md, pyproject.toml
  src/prescam_reproduction/    # schemas, ingestion/privacy, evidence, provider pipeline,
                             # prefixes/boundary/forecasting, metrics/models/training, CLI/resources
  configs/, prompts/          # reference profiles, fake runtime, defensive prompt adaptations
  taxonomy/, schemas/         # versioned labels and Pydantic JSON Schema snapshots
  data/{fixtures,manifests}/  # neutral tests and source inventories; raw stays ignored
  references/                # resource registry, citations, pinned upstream file hashes
  results/reported/          # primary-v1 numbers, never local performance
  docs/, tests/              # research knowledge and targeted offline verification
```

Native schema và defensive extensions riêng; shared contracts/providers không đổi. Không import
CASE/SCRIPTMIND hoặc thêm orchestration sản phẩm. Prompt/config paths dùng checkout, chưa bundle
wheel assets. Đọc [AGENTS](AGENTS.md), status và relevant spec trước thay đổi.
