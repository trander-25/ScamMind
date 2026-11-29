# Implementation status — 2026-11-28

Overall **PARTIALLY_IMPLEMENTED**. Phạm vi offline defensive implementation được hoàn tất;
original experimental reproduction **NOT RUN**. Registry dùng `implementing` để không xem các
neural/scoring backends chưa kiểm chứng là đầy đủ paper implementation.

| Component | Status | Evidence / remaining |
| --- | --- | --- |
| Paper/source/assets analysis |IMPLEMENTED |Đã review supplied PDF 25 trang/A–H; official commits/source mapping, versioned results |
| Resource/data management |IMPLEMENTED core |Pinned downloads, manifests, CSV/JSON/JSONL/directories;100 demo validated |
| Original curated cohort/splits |BLOCKED |Public ZIP 12,237 khác paper 11,573; exact IDs/labels unknown |
| Native/composite/normalized schemas/taxonomy |IMPLEMENTED |33 JSON schemas,9 PTs,20 demo category names, explicit PsyScam mapping |
| Extraction/structuralization/reflection |IMPLEMENTED offline |Shared fake provider, observed-only prompts, audit/fallback/deterministic checks |
| Semantic QC/privacy guarantees |PARTIALLY_IMPLEMENTED |Text/schema/order/redaction checks; human review/semantic correctness not verified |
| Structured export/evidence |IMPLEMENTED |Exclusive JSON/JSONL export outside raw, shared refs/Unicode resolution |
| Task1 prefixes/model adapters |IMPLEMENTED interfaces/data logic |No future labels/text in input, case-level split, missing-context states |
| Position-only/TF-IDF fitting |PARTIALLY_IMPLEMENTED |Executable fit functions, not trained or evaluated |
| MLP/BiLSTM/Transformer/Hierarchical/BERT/RoBERTa |PARTIALLY_IMPLEMENTED |Optional factories/prepared-tensor scaffold/local-checkpoint adapter; Torch runtime not installed/tested |
| Zero-shot numeric scorer |IMPLEMENTED mock |Strict schema/invalid handling; no real model inference |
| Dynamic boundary |IMPLEMENTED selector |First crossing/order/missing-state checks; trained boundary classifier BLOCKED |
| Defensive forecasting |IMPLEMENTED extension |Observed PT hypotheses +refs/bounded recommendations, not original action generator |
| ROC-AUC/AP/AT/action/PT/judge/extension metrics |IMPLEMENTED quantitative core |Hand-computable examples, strict denominators/coverage; no scientific benchmark |
| BERTScore/ROUGE-L |PARTIALLY_IMPLEMENTED |SavedBERTScore contract/optional ROUGE adapter; dependencies/model run deferred |
| Human QC/original generative Task 2 |DOCUMENTED_ONLY / NOT_APPLICABLE runtime |Methods/results preserved, no human study hoặc content generation mới |
| Product/cross-paper integration |DOCUMENTED_ONLY |Proposed mapping only; shared interfaces reused, no product pipeline changes |

## Checks actually run

```powershell
uv sync --all-packages
uv run --locked --package scammind-research-prescam --extra classical pytest research/papers/prescam/tests -q
uv run --locked ruff check research/papers/prescam
uv run --locked ruff format --check research/papers/prescam
uv run --locked mypy research/papers/prescam/src
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli mock-demo
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli training-dry-run
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli inspect-native
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli export-schemas
```

**28 tests passed, 0 failed, 0 skipped**. Ruff check/format và mypy đều passed;
mypy kiểm 19 source files. Demo dùng 5 scripted requests và 3 neutral rounds, mang nhãn MOCK_RESULT.
Training plan validate 9 model methods, không fitting hoặc tải weights. Native inspection xác nhận
100 demo records và 100 unique IDs; 33 schemas đã xuất. Report máy đọc được ở results/verification.json.

Đã kiểm JSON/YAML, local links, downloaded asset/upstream file hashes và import boundaries.
So sánh hash baseline xác nhận CASE, SCRIPTMIND, APP domain, shared packages, apps và pipelines
không bị sửa. Raw data/snapshots đều được Git-ignore; hai upstream snapshots vẫn sạch.

Không chạy real LLM APIs, training, fine-tuning, GPU inference, full processing của supplement,
benchmark lớn, human study hoặc upstream scripts. Optional neural/HF/BERTScore/ROUGE dependencies
chưa kiểm runtime; không dùng skip để che lỗi. Unit/mock scores không chứng minh scientific efficacy.

## Phần cần tiếp tục khi được yêu cầu

Resolve official cohort/rights, lấy exact split/labels/checkpoints, pin run versions và kiểm data leakage.
Validate optional model runtime/preprocessing/training wrappers trong environment phù hợp trước
authorized training. Calibrate boundary/termination score trên benign/Vietnamese payment context;
validate judges/temporal grounding/human protection outcomes. Không áp thresholds từ paper lên production.
Xem [limitations](limitations.md),[reproducibility](reproducibility.md),[integration](integration.md).
