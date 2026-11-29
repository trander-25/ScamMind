# Tech stack và dependency strategy

## Quyết định trong Phase 0

| Công nghệ | Trạng thái và vai trò |
| --- | --- |
| Python 3.12 | Dùng thật; `.python-version`, `>=3.12,<3.13`; chưa kiểm tra 3.13+ |
| uv | Workspace, virtualenv, dependency groups, một `uv.lock` |
| Pydantic v2 | Runtime contracts, validation và JSON Schema |
| AsyncIO | Provider async protocol và offline smoke; không có background worker |
| pytest, pytest-asyncio | Unit tests offline và async provider tests |
| Ruff | Lint, imports và formatting |
| mypy | Strict static checks, Pydantic plugin |
| YAML + PyYAML | Config fake và metadata; safe_load ở tooling |
| Markdown + Mermaid | Tài liệu tiếng Việt và sơ đồ |
| Git | Version control cục bộ; không tạo remote hoặc publish |

FastAPI, HTTPX, SQLAlchemy, psycopg, Pydantic Settings và certifi được lock qua optional extra product. Gemini/OpenAI SDK, PyTorch,
Transformers, scikit-learn, PostgreSQL, Redis, MLflow, Streamlit, Next.js, TypeScript,
Tailwind CSS là định hướng; frontend hiện là HTML/CSS/JavaScript do FastAPI phục vụ cùng origin.
Vận hành native Uvicorn, template systemd/Caddy cho host; chưa public hosting.
Không dùng LangChain, LangGraph, vector database hoặc microservices khi chưa có nhu cầu chứng minh.

## Lý do và ownership

Root là virtual/non-buildable project, phụ thuộc hai shared packages. Workspace còn có member
research/papers/01_case với scammind-research-case; chọn bằng uv --package hoặc sync --all-packages.
`contracts` chỉ cần Pydantic; `llm_providers` cần contracts và Pydantic. PyYAML và type stubs
ở dev group của foundation vì chỉ tooling đọc config; chưa tạo shared config framework. Hatchling là build
backend cho các Python packages, không phải runtime component. Standard library giải quyết phần còn lại.

Phase 1 CASE cũng đọc YAML ở runtime nên khai báo PyYAML trong chính research member, dùng
cùng version/lock đã có; không cài thêm SDK, framework hoặc database. CASE giữ source prompts/
configs riêng và thêm JSON Schema snapshots; Pydantic/shared interfaces không đổi.

SCRIPTMIND thêm member riêng, core dùng shared contracts/providers, Pydantic/PyYAML và stdlib.
SciPy (kéo NumPy) là optional `statistics` extra, lazy import khi inferential tests; không bắt
buộc cho dataset/schema/fake demo. Versions được uv.lock pin. Optional future training
requirements riêng chưa cài/lock/verify GPU compatibility; không Torch/Transformers trong default.

PreScam thêm member độc lập với core shared contracts/providers,Pydantic/PyYAML/stdlib.
Optional `classical` extra dùng scikit-learn cho metric/classical adapters; numeric versions pin
trong uv.lock. Optional Torch/Transformers/HF/text-metric requirements tách default, chưa GPU
runtime verification hoặc model training. Không thêm vendor SDK hoặc infrastructure.

Một lockfile giữ dependency graph nhất quán. Khai báo major bounds cho runtime/tooling; lockfile
pin chính xác version, hashes và nguồn đã resolve. Không sửa lockfile bằng tay. Dùng
`uv sync --locked --all-packages`, không cập nhật dependency ngầm trong CI hoặc reproduction.
Thay dependency có chủ đích bằng `uv add --package ...` hoặc sửa pyproject rồi `uv lock`;
review diff, chạy checks phù hợp và cập nhật docs nếu hành vi thay đổi.

Build backend được khai báo bằng range trong mỗi pyproject; build-time dependencies của backend
không được pin như runtime graph trong uv.lock. Phase 0 đã kiểm tra editable installation, chưa
cam kết wheel builds tái lập theo byte. Nếu cần phát hành artifacts, quyết định pin build toolchain
và ghi môi trường build riêng trước khi tuyên bố reproducible build.

## Mở rộng và giới hạn

Thêm package chỉ khi có implementation; không glob các thư mục README vào workspace. Một paper
cần môi trường GPU/dependency xung đột có thể cần isolation, nhưng phải có ADR và run manifest
riêng; chưa dựng nhiều env trong Phase 0. `uv.lock` không pin nội dung model API, GPU driver,
dataset hoặc prompt: xem [reproducibility policy](../research/REPRODUCIBILITY_POLICY.md).

Nguồn chính thức cho cấu hình workspace: [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)
và [locking/syncing](https://docs.astral.sh/uv/concepts/projects/sync/).

Multi-Level Alignment thêm member core Pydantic/PyYAML/shared contracts/stdlib; SciPy statistics và
Matplotlib plots là optional extras. spaCy/sentence-transformers chỉ optional adapter imports, không
workspace dependencies hoặc pretrained runtime đã verified. No weights/API downloads mặc định.
