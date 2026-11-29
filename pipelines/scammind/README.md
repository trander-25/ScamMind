# Product pipeline

Typed schemas/state, SQL storage, DeepSeek gateway, context-adaptive Engine, deterministic policy,
safety, prompts và knowledge. Product runtime độc lập research implementations theo ADR-0009/0010.
Input checkpoint, quota reservation, request leases và guarded save giữ consistency khi retry,
concurrent requests, timeout hoặc deletion. Dependencies gồm shared contracts/provider protocol
và product optional dependencies trong root pyproject.toml. API composition chọn actual runtime.
Xem docs/architecture/SYSTEM_ARCHITECTURE.md và production readiness review.
