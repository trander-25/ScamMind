# ADR-0003 — Contracts nhỏ và asynchronous provider Protocol

## Status

Accepted — 2026-11-28.

## Context

Foundation cần typed I/O, schema export và test DI mà chưa có nghiên cứu đủ để chuẩn hóa scam
taxonomy hoặc product risk schema; cũng không cần gọi model thật.

## Decision

Tạo sáu contracts Pydantic, reject unknown fields, frozen attributes. Text giữ nguyên để
evidence offsets ổn định, messages dùng tuple. LLMProvider là Protocol có async `generate`
và generic `generate_structured`; fake FIFO validate JSON bằng schema caller cung cấp.
Fake chỉ chấp nhận provider_id=fake, hết response thì raise; không repair/retry hoặc API fallback.

## Alternatives

Vendor client trong consumer tạo coupling; generic dict mất validation; thiết kế full cognitive
schema quá sớm; framework agent/DI/structured-output bổ sung chưa có nhu cầu chứng minh.

## Rationale

Contract-first cho boundary đã rõ; Protocol hỗ trợ DI và Adapter/Strategy substitution mà không
cần base class phức tạp. Fake chứng minh plumbing offline, không giả lập khả năng suy luận.

## Consequences

Chưa hỗ trợ streaming, tool calls, multimodal, retries, timeouts, usage/cost hoặc error taxonomy
trung lập. Adapter thật phải kiểm tra vendor capabilities và schema support; fake pass không
chứng minh vendor parity. Breaking contract cần caller/test/docs và migration decision phù hợp.
