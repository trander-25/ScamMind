# System overview

## Bối cảnh và phạm vi

Social Engineering Scam thường phụ thuộc hoàn cảnh và diễn tiến tương tác. ScamMind hướng đến
hỗ trợ người dùng trước khi hoàn tất giao dịch, thay vì chỉ nhìn tín hiệu kỹ thuật. Full Context,
Partial Context và Limited Context được xử lý bằng grounded context extraction và policy v1.1.
Đây là product heuristics; statistical detection/cognitive impact còn cần evaluation phù hợp.

## Quyết định và lý do

Tổ chức một monorepo theo Research-to-Product Architecture để giữ được bản tái hiện paper
độc lập đồng thời tạo đường chuyển giao có kiểm chứng vào sản phẩm. Modular Monolith là hướng
vận hành hiện tại: các module có ranh giới import, API/web chạy native qua Uvicorn, PostgreSQL
và DeepSeek là external infrastructure. Native hosting templates tại infra và deployment docs.

## Những gì đang có

- Sáu non-root workspace members: `scammind-contracts`, `scammind-llm-providers`,
  `scammind-research-case`, `scammind-research-scriptmind`, `scammind-research-prescam`,
  `scammind-research-alignment`.
- Typed contracts, JSON Schema export, async protocol, scripted fake adapter.
- YAML fake configuration, offline smoke, unit tests và development tooling.
- Policies, registry, paper template, ADR và roadmap.
- CASE offline interview/extraction/batch/schema/metrics với fake providers; không experimental reproduction.

SCRIPTMIND có độc lập native schemas/loaders, fake CSIT/judge, metrics/statistics, CSED records và
training config/dry-run. Không training backend hoặc original empirical reproduction.
[Package architecture](../../research/papers/scriptmind/docs/ARCHITECTURE.md) / ADR-0006.

PreScam có defensive offline data/schema/evidence/reflection, prefix/boundary/model adapters,
metrics và optional training scaffolds. Chưa scientific reproduction hoặc neural runtime validation.
[Architecture](../../research/papers/prescam/docs/architecture.md) / ADR-0007.

Multi-Level Alignment có bốn mathematical measures, manual-boundary preprocessing, prefix hints
và experiment/statistics infrastructure. LoveFraud02 v1 đã acquire; original annotations/settings
và human data thiếu, chưa original experimental reproduction. Xem ADR-0008 và
[package architecture](../../research/papers/making_sense_of_scams/docs/methodology.md).

Product Engine, API và web đã được kiểm tra bằng live HTTP và SQL persistence. Public production
release còn host/TLS/backup/latency verification. CASE reproduction vẫn là research riêng.
Thư mục dự trữ được giữ bằng README có trách nhiệm, không bằng Python implementation giả.

## Quan hệ và mở rộng

Research dùng contract/provider trung lập; experimental pipelines sẽ ghép các phương pháp để
đánh giá; reusable capabilities chỉ xuất hiện khi đã xác định khả năng dùng lại. Product pipeline
chỉ nhận năng lực đã qua promotion gate. Applications cung cấp entry point, không sở hữu thuật toán.
Evaluation tách khỏi pipeline để giữ phép so sánh độc lập.

Phase 1 offline CASE đã triển khai; model/data evaluation và original resources vẫn chưa có.
Product scope đã được yêu cầu và triển khai theo ADR-0009/0010.
Xem [master architecture](MASTER_ARCHITECTURE.md) và
[ADR-0001](../decisions/0001-research-to-product-monorepo.md).
