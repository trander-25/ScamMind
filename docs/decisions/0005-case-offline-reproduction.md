# ADR-0005 — CASE offline reproduction với explicit fidelity gaps

## Status

Accepted — 2026-11-28. Chỉ cho research package; không promotion capability hoặc product integration.

## Context

Người dùng yêu cầu Phase 1 và cung cấp PDF v2 đã pin SHA-256. Paper công bố component/data
flow và một phần schema, nhưng không original prompts/golden data/full enums/model parameters
hay Google risk engine. Shared provider/contracts đủ dùng, không cần dependency framework mới.

## Decision

Thêm explicit uv member `research/papers/01_case`, distribution scammind-research-case, import
case_reproduction. Reuse shared contracts/LLMProvider/FakeLLMProvider không đổi public interface.
Dùng modules schemas/interfaces/configuration/storage thay thư mục rỗng; tách Generator/Safety/
Decision/Agent và extractor validation theo trách nhiệm thực.

Open string catalogs giữ incomplete enum; chỉ implication NOT_SCAM => False được nguồn viết rõ.
Strict bool/nonblank/extra-forbid/null handling là project profile, không full Google schema.
Project prompts/ICL/marker/flags/config ghi EXTENSION. Fake/memory là mặc định duy nhất runnable.

Generator/Safety dispatch song song; deterministic precedence stop → safety missing → unsafe →
turn cap → generator validity/termination. Component error fail closed. Explicit stop signal không
gọi LLM. Manual bounded async batch xử lý completed transcripts, record sanitized errors, retry
chủ đích; export only thay downstream algorithms không công bố.

## Alternatives

Closed enum giả định Table I đầy đủ sẽ reject Fig.3/new categories không căn cứ. Full fake
Google risk engine hoặc invented judge rubrics tạo fidelity sai. New provider/framework riêng
duplicate foundation. Distributed queue/DB không cần cho offline demonstration; generic workflow
engine/schema adapter framework chưa có nhiều method để chứng minh nhu cầu.

## Rationale

Giữ architecture học được từ paper, seams thay component/provider/storage và traceability rõ;
chạy offline có kiểm chứng mà không nhầm implementation verification với scientific reproduction.
Exact-match metrics chỉ làm phép so label, không giả expert/LLM judge hoặc enforcement impact.

## Consequences

Memory không durable/exactly-once, locks theo instance và không timeout/retry network. Prompt
semantic quality chưa evaluate; base safeguards/model behavior gốc vẫn blocked. Only subset
compatible, full schema cần adapter/profile mới. CASE không phụ thuộc paper khác; product vẫn
không import research. Live evaluation cần task/budget/source/annotation/run evidence riêng.
