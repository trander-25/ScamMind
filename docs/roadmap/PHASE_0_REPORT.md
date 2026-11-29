# Phase 0 report

Đây là snapshot lịch sử khi bàn giao Phase 0. Trạng thái mới nhất sau Phase 1 xem
[CASE implementation report](../../research/papers/01_case/docs/IMPLEMENTATION_STATUS.md).

Trạng thái: **Phase 0 hoàn tất — 2026-11-28**. Phase 1 chưa bắt đầu. Đây là báo cáo kiểm tra
foundation, không có kết quả research hoặc benchmark.

## Phạm vi bàn giao

Monorepo có ownership rõ; hai uv packages thật; sáu contracts; provider protocol/fake;
documentation tiếng Việt, AGENTS, ADR, registry năm nguồn và reusable paper template.
Ứng dụng, pipelines, capabilities, evaluation methods và infrastructure chỉ có tài liệu.

## Các file quan trọng

| Nhóm | Điểm vào |
| --- | --- |
| Project và quy tắc agent | [README](../../README.md), [AGENTS](../../AGENTS.md), [PLANS](../../PLANS.md), [CHANGELOG](../../CHANGELOG.md) |
| Architecture và docs | [INDEX](../INDEX.md), [MASTER_ARCHITECTURE](../architecture/MASTER_ARCHITECTURE.md), [DEPENDENCY_RULES](../architecture/DEPENDENCY_RULES.md), [ADRs](../decisions/README.md) |
| Workspace | [pyproject.toml](../../pyproject.toml), [uv.lock](../../uv.lock), [Python version](../../.python-version) |
| Contracts | [conversation.py](../../packages/contracts/src/scammind_contracts/conversation.py), [model.py](../../packages/contracts/src/scammind_contracts/model.py) |
| Provider | [protocol.py](../../packages/llm_providers/src/scammind_llm_providers/protocol.py), [fake.py](../../packages/llm_providers/src/scammind_llm_providers/fake.py) |
| Research foundation | [registry](../../research/registry.yaml), [template](../../research/templates/paper/README.md), [traceability matrix](../../research/templates/paper/docs/TRACEABILITY_MATRIX.md) |
| Tooling | [offline smoke](../../scripts/offline_smoke.py), [schema export](../../scripts/export_schemas.py), [fake config](../../configs/models/fake.yaml) |
| Verification | [contracts tests](../../tests/test_contracts.py), [provider tests](../../tests/test_providers.py), [config test](../../tests/test_configuration.py), [boundary tests](../../tests/test_package_boundaries.py) |

## Kiểm tra đã thực chạy

Môi trường: Windows, Python 3.12.14, uv 0.12.10; versions còn lại pin trong uv.lock.

| Lệnh / kiểm tra | Kết quả |
| --- | --- |
| `uv sync --all-packages` | Resolve, build editable và cài thành công hai workspace packages/tooling |
| `uv lock --check` | Pass; lock nhất quán với workspace |
| `uv run --locked pytest` | **45 passed**, không skipped; fixtures offline |
| `uv run --locked ruff check .` | Pass |
| `uv run --locked ruff format --check .` | Pass |
| `uv run --locked mypy` | Pass, 14 Python source files |
| `uv run --locked python scripts/offline_smoke.py` | In synthetic fixture `offline OK`, không network/model API |
| `uv run --locked python scripts/export_schemas.py` | Xuất đủ sáu JSON Schema; kiểm tra JSON object và extra fields bị cấm |
| Kiểm tra tài liệu/metadata bằng script một lần | Local Markdown link targets tồn tại; năm registry IDs duy nhất, queued/not_assessed; template YAML hợp lệ |

Unit tests gồm validation/JSON round-trip/extra-field rejection, evidence Unicode spans và
dangling references, config constraints, async provider FIFO, exhaustion, schema parse failures,
DI, concurrent dispatch trong một event loop và dependency boundaries của hai packages thực tế.
Tests không xác nhận hiệu quả phát hiện scam hoặc tính tương thích vendor thật.

Schema outputs nằm trong `artifacts/schemas/`, Git-ignore; template `artifacts/README.md` vẫn
được theo dõi bình thường. Git repository đã khởi tạo tại root; không tạo commit hoặc remote.

## Kiểm tra chưa chạy

Không chạy real LLM calls, benchmarks, dataset download, training/fine-tuning, load tests,
costly E2E hoặc live evaluation theo scope Phase 0. Chưa có API/web để kiểm tra. Chưa chạy
trên OS/Python minor khác, hosted CI hoặc kiểm tra reproducible wheel build.

## Assumptions và giới hạn

Python 3.12 là môi trường duy nhất được nhắm tới; API/UI và vendor behavior chưa được kiểm
tra. Catalog chỉ xác minh metadata nguồn, không là full paper review. Không có hosted CI hoặc
remote được cấu hình. Fake kiểm tra boundary mechanics, không chứng minh scam detection.

## Công việc tiếp theo

Một nhiệm vụ riêng có thể bắt đầu CASE source review theo
[roadmap](CASE_PHASE_1.md). Không tự chuyển Phase 1.
