# ADR-0002 — Python 3.12 và uv workspace tối thiểu

## Status

Accepted — 2026-11-28.

## Context

Cần môi trường foundation có thể sync và kiểm tra mà không kéo SDK/model/training stack chưa dùng.

## Decision

Root non-buildable project, hai explicit workspace members `contracts`, `llm_providers`, src
layout, import roots riêng và Hatchling build backend. Python `>=3.12,<3.13`, một uv.lock.
Pydantic v2 runtime; pytest/pytest-asyncio/Ruff/mypy/PyYAML/type stubs trong dev group.

## Alternatives

Một root Python package làm mờ package boundary; glob mọi thư mục bắt cả placeholder; nhiều
lockfiles/môi trường sớm tăng công sức đồng bộ; cài toàn future stack gây dependency bloat.

## Rationale

Chỉ cài những gì dùng thật. Explicit members giúp thêm module có chủ đích. Một lock hỗ trợ
reproduction của tooling; Python minor giới hạn theo mục tiêu hiện tại, không ngầm tuyên bố
tương thích mọi version mới.

## Consequences

FastAPI và vendor SDK chưa được cài dù là định hướng. Mỗi member mới phải cập nhật workspace,
consumer dependency, lock và checks. Lockfile không bảo đảm reproducibility của model API/data.
