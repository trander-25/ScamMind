# ADR-0007 — PreScam versioned defensive offline research

- Status: Accepted
- Date: 2026-11-28
- Scope: research/papers/prescam và explicit workspace member.

## Context

Nhiệm vụ yêu cầu independent research module, resource discovery, data pipeline, Task1 adapters,
boundary/evaluation và defensive adaptation của Task2. Supplied PDF là 25-page arXiv v1; publication
hiện COLM2026final 28 pages. Officialsource/demo đã có nhưng không LICENSE file. Publicpublisher
supplement12,237records khác paper11,573; source splits/boundary labels/checkpoints chưa có.

## Decision

Giữ primary-v1profile/results riêng khỏi conference additions/source profiles. Tạo native→composite
adapter rõ, normalized evidence/provenance extensions paper-local. Shared Conversation/EvidenceReference/
LLMProvider tái sử dụng, không đổi shared contracts hoặc importpaperkhác. Defaultfake, no live APIs.

Task1 evaluation dùng source-resolved ROC-AUC/AP; ghi v1 trajectory-AUC discrepancy, test calibration và
invalid/firing coverage. Task1no-validation 80/20 giữ riêng boundary 8:1:1/source/improvedproposals.
Task2 runtime chỉ defensive hypotheses/stored prediction evaluation, no continuation generator.

Raw assets/snapshots ignored, hashed, không vendor source. Publicaccess không cho phép redistribution
hoặc bỏprivacy review. Exact cohort mismatch giữ blocker, không tự filter để khớp count. Optional
sklearn extra cho quantitativecore, neural/textdependencies tách default và ghi unverified runtime.

## Alternatives và rationale

Copyupstream thiếu grant rõ và có sideeffects; chạy full benchmark/training ngoài phạm vi. Đổi tất cả
rawfields sang shared risk schema làm mất native fidelity. Dùng latestfinalnumbers ghi đè suppliedv1
sẽ làm sai provenance/tablelocators. Adapter/version profiles giữ knowledge và reviewability.

## Consequences

Có offline code/neutral tests nhưng overall PARTIALLY_IMPLEMENTED do model backends chưa verify/
trained và original cohort/resources thiếu. Không claim paper performance, product safety hoặc reduced
losses. Cross-paper/productpromotion cần evaluation/rights/ADR mới; không tự bắt đầu sau task này.
