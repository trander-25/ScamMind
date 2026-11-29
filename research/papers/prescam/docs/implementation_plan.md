# Implementation plan — 2026-11-28

## Discovery và evidence trước implementation

Đã đọc root AGENTS/docs INDEX/PLANS, dependency/testing/fidelity policies, Research Package Template,
shared Conversation/EvidenceReference/ModelRequest/LLMProvider và cấu trúc CASE/SCRIPTMIND.
Không có PsyScam module chung hoặc neutral dataset/benchmark implementation được promotion.
Không import utilities từ paper khác để tránh vi phạm dependency rules; sklearn metrics là
external standard implementation cho các phép đo đã có thay vì tạo shared abstraction mới.

Primary PDF: arXiv:2605.12243v1, 25 trang, 12 May 2026; hash
`c78ede4911e033fcb04b98b29e775c011a51fac7f6a3fb64bdf06153d01883d3`.
Đã đọc toàn văn/A–H, xem figures/tables và prompts. COLM 2026 publication/source hiện đã có;
bản conference 28 trang khác version. Native demo có 100 records, PsyScam D2 có 730 records,
PTs.csv có 9 labels. Full PreScam/PsyScam còn controlled access. Không thực thi upstream scripts.

## Thứ tự và acceptance

1. Lưu metadata, resource manifest, source/version comparison, taxonomy và paper results.
2. Implement native/nullable/normalized schemas, PT mapping và evidence references.
3. Implement local CSV/JSON/JSONL ingestion, privacy redaction/review states và integrity checks.
4. Implement fake-provider extraction→structuralization→reflection, deterministic verification,
   audit và controlled export. Bản reflection lỗi không tự được chấp nhận là tốt hơn.
5. Implement prefix construction, case-level split, Task 1 model adapters/config/training scaffolding,
   dynamic boundary và defensive forecasting có abstention; không generator nguyên bản Task 2.
6. Implement offline stored-prediction metrics/judge interfaces và extensions riêng; không live eval.
7. Viết targeted tests, chạy Ruff/mypy/demo, đồng bộ registry/root architecture/status.

Mỗi component có input/output, source, assumptions và status ở docs/architecture/schema/metrics/
experiments và traceability. Chỉ đánh IMPLEMENTED với executable code và verification thực tế.
Optional neural factories/scaffolding chưa được chạy khi thiếu GPU dependencies/weights phải
PARTIALLY_IMPLEMENTED; không cài training stack chỉ để gọi import hoặc chạy benchmark.

## Decisions / known fidelity gaps

- V1 §5.1 gọi AUC là area under risk trajectory nhưng source metrics.py dùng binary ROC-AUC.
  Local dùng source-resolved ROC-AUC, không coi đó là monotonicity metric.
- Task1 source dùng pair training/all testing, k=1, scammed_only; no-validation 80/20 profile giữ riêng
  khỏi Task2 boundary source 8:1:1 train/val/test và improved calibration proposal.
- Native fields scam_type/description khác composite schema scam_category/original_narrative.
  Adapter explicit, raw immutable; EvidenceSpan/status/audit là EXTENSION.
- No LICENSE upstream; pinned private snapshots, independent code, no vendoring.
- No legitimate BBB bulk export verified: local import adapter, không crawler/access bypass.
