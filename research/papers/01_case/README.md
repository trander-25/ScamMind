# CASE — offline research implementation

Package `scammind-research-case`, import `case_reproduction`, nằm trong uv workspace chung.
Nguồn chuẩn là PDF **arXiv:2508.19932v2**, 7 trang, version 01/05/2026; metadata/hash tại
[paper.yaml](paper.yaml), cách kiểm chứng tại [references](references/README.md).

Phase 1 tái hiện architecture có thể xác định từ paper bằng fake providers: interview với
Generator/Safety song song, deterministic Decision Logic, session/transcript memory store,
schema-guided ICL extraction, explicit asynchronous batch, validated intelligence và JSON export.
Không gọi Gemini/OpenAI, không có Google dataset/prompt, production enforcement hoặc tuyên bố
đã tái lập experimental performance. Full/Partial/No Context chưa là product flows.

## Chạy từ repository root

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-case python -m case_reproduction.demo
uv run --locked --package scammind-research-case pytest research/papers/01_case/tests
uv run --locked --package scammind-research-case ruff check research/papers/01_case/src research/papers/01_case/tests
uv run --locked --package scammind-research-case mypy research/papers/01_case/src research/papers/01_case/tests
```

Demo in JSON `artifact_kind=synthetic_orchestration_demo`, `scientific_evaluation=false`, hai
decisions generated/termination, transcript bốn messages và intelligence FAKE_JOBS đã validate.
Lần đầu sync có thể cần mạng tải dependency; demo/test chỉ dùng fixtures offline. Có thể truyền
`--config` và `--fixture`; mọi paths assets tương đối tính theo config/manifest, không sys.path.
Prompts/configs là source assets truyền qua path, chưa bundle trong wheel; dùng repository checkout.

## Tài liệu theo nhiệm vụ

| Cần hiểu/sửa | Tài liệu |
| --- | --- |
| Hiểu paper gốc theo toàn bộ sections | [PAPER_SUMMARY](docs/PAPER_SUMMARY.md) |
| Sửa behavior/đối chiếu source | [TECHNICAL_SPEC](docs/TECHNICAL_SPEC.md), [TRACEABILITY_MATRIX](docs/TRACEABILITY_MATRIX.md) |
| Sửa orchestration/storage | [ARCHITECTURE](docs/ARCHITECTURE.md), [COMPONENTS](docs/COMPONENTS.md) |
| Sửa extraction/schema | [DATA_SCHEMA](docs/DATA_SCHEMA.md), [schemas](schemas/README.md) |
| Sửa provider/config/prompts | [MODELS_AND_PARAMETERS](docs/MODELS_AND_PARAMETERS.md), [prompt metadata](prompts/manifest.yaml), [configs](configs/README.md) |
| Chuẩn bị evaluation | [DATASET](docs/DATASET.md), [EXPERIMENTAL_SETUP](docs/EXPERIMENTAL_SETUP.md), [EVALUATION_METRICS](docs/EVALUATION_METRICS.md), [PAPER_RESULTS](docs/PAPER_RESULTS.md) |
| Biết giới hạn và hướng mới | [LIMITATIONS](docs/LIMITATIONS.md), [RESEARCH_INSIGHTS](docs/RESEARCH_INSIGHTS.md), [PRODUCT_INTEGRATION](docs/PRODUCT_INTEGRATION.md) |
| Tái chạy/đánh giá trạng thái | [REPRODUCTION_GUIDE](docs/REPRODUCTION_GUIDE.md), [IMPLEMENTATION_STATUS](docs/IMPLEMENTATION_STATUS.md) |

## Trách nhiệm và phụ thuộc

Method/spec/schema CASE thuộc package này; shared contracts/provider không đổi. Không import
paper khác, apps, product hoặc capabilities. Không đặt business risk policy, full Google schema
tự bịa, real-data payloads hoặc secrets ở đây. Thay component qua protocols trong `interfaces.py`;
thay schema qua adapter rõ ràng, giữ original subset semantics. Promotion cần evaluation và ADR.
Đọc [AGENTS](AGENTS.md) và [root rules](../../../AGENTS.md) trước sửa; update code/spec/matrix/status
cùng thay đổi. Chi tiết không công bố được ghi là gaps, không tự trình bày extension như Google.
