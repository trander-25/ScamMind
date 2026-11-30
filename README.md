# ScamMind public demo

UI refinement mới ở local develop: gửi chat trực tiếp, Integration B2B2C và chat/phone fit
mobile viewport; chưa push/deploy. [Review](docs/validation/MOBILE_DEMO_REFINEMENT.md).

**https://scammind.pacevant.live** — native/systemd + Nginx HTTPS, deploy từ `main`.
Real DeepSeek/SQL/SSE và bounded browser/API smoke đã xác minh; partner payment dữ liệu synthetic
theo strict Mock boundary, không real payment execution. [Deployment report](docs/validation/VPS_DEPLOYMENT_2026-11-30.md).

Quy tắc: khi được yêu cầu push, cập nhật `develop` rồi merge/push `main`; **chỉ deploy/pull VPS
khi user yêu cầu deploy lại**, không auto-deploy. [Runbook](docs/deployment/NATIVE_DEPLOYMENT.md)
· [Git workflow](docs/deployment/GIT_RELEASE_WORKFLOW.md). Giới hạn static-only bên dưới là lịch sử
của đợt refactor trước authorization deployment, không thay actual report mới.


# ScamMind — Context-Adaptive Cognitive Defense

ScamMind giúp người dùng nhận diện sự thao túng và tự kiểm chứng quyết định tài chính.
Mô hình B2B2C: cung cấp Engine/REST API cho ngân hàng, ví và nền tảng thanh toán; người dùng
trải nghiệm trong ứng dụng đối tác. Đối tác giữ tài khoản, fraud detection và quyết định thanh toán.

Ba ranh giới: **Mock Partner demo-only → Integration API → ScamMind Core thực**. Personal Protection
và Phone Simulator dùng chung Core/JointTurn, không hai AI pipelines. Normal/quick screen zero LLM;
khi cần AI và user consent mới mở phiên. Partner hard block không thể bị AI mở chặn.

Bốn tab **Trang chủ**, **Kiểm tra an toàn**, **Mô phỏng giao dịch**, **Tích hợp**, VI/EN.
Nine synthetic scenarios; không copy PII/assets MoMo và không hardcode AI verdict.
[Demo](docs/DEMO_GUIDE.md) · [Architecture](docs/architecture/SYSTEM_ARCHITECTURE.md) ·
[ADR-0015](docs/decisions/0015-cognitive-defense-partner-boundary.md) · [AI context](SCAMMIND_AI_CONTEXT.md).

Revision refocus: source lint/type checking + frontend build/static screenshots, **chưa xác minh
API/SQL/AI hoặc test suite trên code mới**, không deploy/push. Startup từng SQL timeout; xem
[review và acceptance pending](docs/validation/COGNITIVE_DEFENSE_REVIEW.md). Số test/live samples
ở các report cũ chỉ áp dụng revision cũ, không chứng nhận chất lượng/production của refactor này.

```powershell
uv sync --locked --extra product
$env:PYTHONPATH='.'
./scripts/start_product.ps1
```

Web http://127.0.0.1:8080 và Swagger http://127.0.0.1:8080/docs.

Trợ lý AI có một ô chat, phản hồi thao tác ngay và dùng 202/background task để hiển thị kết quả
trước final database save. Cache/task hiện yêu cầu một worker; SQL guards vẫn nằm trước paid
inference và forced kill có thể mất dữ liệu pending. [ADR-0012](docs/decisions/0012-interactive-background-persistence.md)

Joint streaming, context 64.000 ký tự/field và rate limits mới theo
[ADR-0013](docs/decisions/0013-joint-streaming-long-context.md). Năm tình huống synthetic có
tham khảo benchmark đã kiểm tra với API thật; một browser sample có text đầu 6,682s, hoàn tất
12,249s. Đây chưa là SLO hoặc full quality benchmark. [Review](docs/validation/LATENCY_AND_CONTEXT_REVIEW.md)
Xem [setup](docs/deployment/LOCAL_SETUP.md), [status](docs/IMPLEMENTATION_STATUS.md),
[architecture](docs/architecture/SYSTEM_ARCHITECTURE.md), [checks](docs/validation/SMOKE_TEST_RESULTS.md).
Submission tạo qua `uv run --locked python scripts/package_submission.py` tại local/scammind-submission.zip.

## Research workspace

ScamMind hướng đến hỗ trợ người dùng trước giao dịch có nguy cơ Social Engineering Scam:
hiểu ngữ cảnh hội thoại, nhận diện dấu hiệu thao túng tâm lý và hỗ trợ quyết định an toàn.
Full Context, Partial Context và No Context là ba mục tiêu nghiên cứu. Repository đã có
**Phase 0 foundation, CASE, SCRIPTMIND, PreScam và Multi-Level Alignment offline research**.
Product runtime đã có live integration, còn statistical detection/cognitive impact cần evaluation phù hợp.

Foundation gồm uv workspace, sáu Pydantic contracts, asynchronous LLMProvider protocol,
FakeLLMProvider, configuration mẫu và test offline. CASE có research package tách biệt với
Generator/Safety, interview state, batch extraction, partial schema và evaluation contracts.
API/web và product pipeline được triển khai riêng tại apps/api/web và pipelines/scammind theo
ADR-0009/0010. Google dataset và experimental performance reproduction chưa có.

## Bắt đầu

Cần Git và uv. Python được cố định ở nhánh 3.12 bởi `.python-version` và `requires-python`.
Chạy tại repository root, trên PowerShell hoặc shell tương đương:

```powershell
uv python install 3.12
uv sync --locked --all-packages
uv run --locked python scripts/offline_smoke.py
uv run --locked --extra product pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
```

Smoke in JSON `{"source":"synthetic_fixture","text":"offline OK"}`. Đây là fixture kiểm tra
plumbing, không phải kết quả model hoặc nghiên cứu. Không cần API key, `.env`, database hay GPU.
Lần đầu sync cần mạng để tải dependency; chạy fake provider sau đó không dùng mạng.

Xuất JSON Schema khi cần: `uv run --locked python scripts/export_schemas.py`.
Output nằm trong `artifacts/schemas/`, không được Git theo dõi; Python contracts là nguồn chuẩn.

CASE demonstration (synthetic, không phải scientific evaluation):

```powershell
uv run --locked --package scammind-research-case python -m case_reproduction.demo
uv run --locked --package scammind-research-case pytest research/papers/01_case/tests
```

Đọc [CASE package](research/papers/01_case/README.md) và
[Phase 1 report](research/papers/01_case/docs/IMPLEMENTATION_STATUS.md) để chạy, sửa component và
hiểu gaps so với paper. Root pytest bao gồm foundation/product tests, dùng --extra product. Research tests được chọn
bằng path riêng.

SCRIPTMIND có native loaders/schemas, CSIT/parser, judge/metrics, SBS/statistics, CSED contracts
và training dry-run; chỉ chạy fake fixtures. [Package/docs/status](research/papers/scriptmind/README.md)
ghi rõ full CSID restricted, missing original resources và license limits.

```powershell
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli mock-demo
uv run --locked --package scammind-research-scriptmind --extra statistics pytest research/papers/scriptmind/tests -q
```

PreScam thêm defensive structuralization/evidence/reflection, prefix/boundary/model adapters và
offline metrics. Neural scaffolds chưa runtime-verified; scientific benchmark chưa chạy.
[Package/docs/status](research/papers/prescam/README.md) giữ nguyên bản arXiv v1 và riêng nguồn COLM final.

```powershell
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli mock-demo
uv run --locked --package scammind-research-prescam --extra classical pytest research/papers/prescam/tests -q
```

Multi-Level Alignment có lexical/syntactic Jaccard, semantic/situation cosine, speaker EMA,
manual annotation preprocessing, prefix hints và experiment/statistical utilities. LoveFraud02 v1
83 files đã acquire/hash-verify; original experiments/human study chưa chạy.
[Package/resources/status](research/papers/making_sense_of_scams/README.md).

```powershell
uv run --locked --package scammind-research-alignment python -m scam_alignment_reproduction.cli demo
uv run --locked --package scammind-research-alignment --extra statistics --extra plots pytest research/papers/making_sense_of_scams/tests -q
```

## Bản đồ repository và tài liệu

| Vùng | Trách nhiệm | Trạng thái |
| --- | --- | --- |
| `packages/contracts`, `packages/llm_providers` | Contracts và provider boundary | Có code, có test offline |
| `packages/shared`, `packages/capabilities` | Infrastructure trung lập, năng lực được promotion | Chỉ có README |
| `research` | Registry, template và paper implementations độc lập | CASE/SCRIPTMIND/Alignment offline; PreScam có gaps; APP knowledge docs; original experiments chưa reproduce |
| `pipelines` | Baseline, experiment, product orchestration | Chỉ có README |
| `apps` | API, web và research lab | Chưa triển khai |
| `evaluation`, `data`, `configs`, `infra` | Đánh giá, dữ liệu, cấu hình, môi trường | Hướng dẫn; chỉ config fake có thể chạy |

Đọc [docs/INDEX.md](docs/INDEX.md) để tìm tài liệu theo nhiệm vụ.
Các điểm vào chính: [kiến trúc](docs/architecture/MASTER_ARCHITECTURE.md),
[development guide](docs/development/DEVELOPMENT_GUIDE.md),
[research workflow](docs/research/RESEARCH_WORKFLOW.md), [AGENTS.md](AGENTS.md),
[PLANS.md](PLANS.md), [CHANGELOG.md](CHANGELOG.md).

## Phạm vi trách nhiệm và mở rộng

Root chỉ điều phối workspace, tooling và quy tắc chung; không đặt business logic tại đây.
Mỗi vùng có README về thành phần được phép, phụ thuộc và cách mở rộng.
Paper độc lập; shared packages không phụ thuộc research/product. Thêm code khi có nhiệm vụ
cụ thể, không tạo Python package rỗng. Xem [dependency rules](docs/architecture/DEPENDENCY_RULES.md).

## Native VPS demo trên develop

main lưu snapshot ban đầu; develop chứa cache/pool/queue theo VPS 2 vCPU/3 GB, atomic checkpoint,
adaptive model questions và safe readable chat. [VPS profile và evaluation](docs/validation/VPS_DEMO_REVIEW.md).
Một worker, 6 active turns, cache payload64MiB, external PostgreSQL/DeepSeek thật. Nút Ghi lại
sự việc đã bỏ, lịch sử chat giữ nguyên. Hosting/TLS/Linux resource SLO chưa được verify trên VPS.

Frontend 30/11: [Design System](docs/frontend/DESIGN_SYSTEM.md), [Components](docs/frontend/COMPONENTS.md), [Performance](docs/frontend/PERFORMANCE.md), [actual UI review](docs/validation/UI_SYSTEM_REVIEW.md). Static build: npm ci --prefix scripts/frontend --ignore-scripts rồi node scripts/build_frontend.cjs; launcher tự build khi tools đã cài.

Visual revision theo HTML MoMo do user cung cấp: [reference/scope](docs/validation/SAVED_HTML_DESIGN_REVIEW.md). Artwork conversation và font Nunito mở là assets riêng của ScamMind; không retest ở lượt visual này.
