# Development guide

## Thiết lập

Đọc [AGENTS](../../AGENTS.md), [INDEX](../INDEX.md) và README của vùng cần sửa. Chạy từ root:

```powershell
uv python install 3.12
uv sync --locked --all-packages
uv run --locked python scripts/offline_smoke.py
```

Không cần activate `.venv`; `uv run` chọn môi trường project. `.env.example` giải thích Phase 0
không cần key. Product dùng Pydantic Settings với .env. Không thêm SDK/database để chạy fake. Nếu uv báo Python
launcher trùng tên, kiểm tra `uv run --locked python --version`; không ghi đè launcher hệ thống
khi interpreter 3.12 đã được uv nhận diện.

## Vòng làm việc

Xác định contract và caller trước khi sửa; chọn module theo dependency rules. Cập nhật tài liệu
bị ảnh hưởng trong cùng diff, thêm unit test cho validation/hành vi mới có ý nghĩa. Dùng kiểm tra
theo [testing policy](TESTING_POLICY.md); với foundation dùng:

```powershell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv lock --check
```

Để format chủ đích: `uv run --locked ruff format .`. Không dùng auto-fix rộng lên code không
liên quan. Git chưa có remote/commit được tạo tự động; review diff trước khi commit theo workflow
của nhóm. Không commit `.venv`, secrets, datasets hoặc generated artifacts.

## Dependency và lỗi môi trường

Root là project điều phối, không phải Python distribution. Hai member có pyproject riêng,
được cài editable; import bằng `scammind_contracts`, `scammind_llm_providers`, không sửa sys.path.
Nếu import lỗi, sync bằng lockfile và kiểm tra interpreter; không copy package vào app.
`uv sync` có thể tải dependency trong lần đầu, còn smoke/tests không cần model API.
Khi thêm member/dependency, làm theo [Adding a module](ADDING_A_MODULE.md) và cập nhật lockfile.

## Giới hạn

API và frontend native chạy qua scripts/start_product.ps1. Production runtime/host setup tại
docs/deployment/NATIVE_DEPLOYMENT.md. CI hosted và public deployment còn pending.
Các lệnh trên kiểm tra foundation, không chứng minh hiệu quả chống scam.
