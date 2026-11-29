# Smoke test ngày 2026-11-29

Lịch sử đợt hardening trước joint streaming. Trạng thái/cấu hình/budget mới nhất ở
[LATENCY_AND_CONTEXT_REVIEW](LATENCY_AND_CONTEXT_REVIEW.md) và [ADR-0013](../decisions/0013-joint-streaming-long-context.md).

Rà soát và accounting mới nhất tại [PRODUCTION_READINESS_REVIEW.md](PRODUCTION_READINESS_REVIEW.md).
Các số liệu dưới đây là lịch sử trước hardening HTTP/browser. Tổng hiện tại là 28 attempts,
24 provider completions, 20 offline tests pass, native runtime.

## Kiểm tra sau khi thay key

Key mới xác thực GET /models HTTP 200. Danh sách model có deepseek-flash và deepseek-v4-pro.
Chọn deepseek-flash theo bảng giá thấp nhất, giữ thinking disabled và pricing bảo thủ như cấu hình.
Nguồn đối chiếu https://api-docs.deepseek.com/quick_start/pricing/ ngày 2026-11-29.

`scripts/product_smoke.py` đã chạy xong với PostgreSQL runtime và DeepSeek thật. 12 inference calls
thành công, không retry, qua 6 lượt. Mọi lượt pass structured output parsing, evidence ID/excerpt
validation và defense output validation. Session load/revision assertions và cleanup đều hoàn tất.

| Scenario | Actual behavior | Review |
| --- | --- | --- |
| A turn 1 | LIMITED_CONTEXT, unknown, ASK_CONTEXT, hỏi purpose | Pass cho mục tiêu cold-start |
| A turn 2 | PARTIAL_CONTEXT, elevated, RECOMMEND_VERIFICATION, hỏi verification | Pass cho cập nhật từ thông tin mới |
| A turn 3 | PARTIAL_CONTEXT, high, PAUSE_AND_VERIFY sau time pressure/secrecy | Pass cho protective intervention |
| B | PARTIAL_CONTEXT, high, PAUSE_AND_VERIFY, giải thích transfer/urgency/secrecy | Partial, đã cảnh báo nhưng FULL_CONTEXT không được model xác nhận |
| C | PARTIAL_CONTEXT, elevated, hỏi purpose và hướng dẫn verification | Pass cho clarification từ một đoạn external conversation |
| D | PARTIAL_CONTEXT, unknown, ASK_CONTEXT về payment timing, ghi nhận counter-evidence | Partial, không cảnh báo high nhưng chưa terminal legitimate flow |

Observations còn tồn tại gồm câu trả lời dài, lời khuyến nghị tạm dừng có thể lặp, optional evidence
reason có nhắc screenshot trong khi upload chưa implement, và question_key có thể rỗng dù có câu hỏi.
Những điểm này cần kiểm tra/điều chỉnh trong nhiệm vụ hoàn thiện product, chưa coi là acceptance hoàn chỉnh.
Chưa chạy lại A–D vì không có schema/runtime failure và không cần tiêu thêm budget chỉ để lặp fixtures.

Token usage của 12 successful calls là 23,872 input và 8,023 output. Estimated cost theo peak cache-miss
rates cấu hình là 0.0167892 USD. Ledger giữ thêm 4 failed attempts từ key cũ, chưa biết actual billing.
Lifetime tổng 16 attempts, tổng reservation 0.063834 USD. Còn tối đa 14 attempts và 0.436166 USD
reservation trong budget gốc. Không reset counters. LIVE_TEST_ENABLED trong .env vẫn false.

API đã restart với key mới, health/ready HTTP 200. Các smoke calls trên gọi Engine trực tiếp;
UI qua HTTP dùng live model chưa được interaction-test trong lần này. Không suy ra accuracy hoặc
cognitive impact từ sáu lượt synthetic. Detailed outputs nằm trong local/live_smoke.json được ignore.

## Lần kiểm tra với key đầu, giữ để truy xuất lịch sử

| Kiểm tra | Kết quả thực tế |
| --- | --- |
| Server type qua TLS verify-full | PostgreSQL 17 trên TiDB Cloud Starter PostgreSQL compatibility |
| Create database/runtime role/tables | Thành công, database scammind và role scammind_runtime |
| Runtime login và SELECT | Thành công sau tenant-prefix adjustment |
| Synthetic session create/load/update/delete | Đã thực hiện trong 4 live smoke attempts, load revision assertion pass, cleanup session riêng |
| Offline targeted tests | 8 passed, Starlette HTTPX deprecation warning |
| Ruff product scope | Passed |
| mypy product scope | Passed |
| JS syntax check | node --check pass |
| DeepSeek GET /models | HTTP 401 |
| Scenarios A/B/C/D | Mỗi scenario thất bại tại intelligence call, ai_unavailable fallback |

Inference attempts 4. Provider chưa cung cấp token usage. Actual billed amount chưa xác minh.
Reserved conservative estimated exposure 0.0168456 USD; không coi đây là actual charge.
Lần kiểm tra /models là metadata request, không inference. Không retry inference sau xác nhận 401.
Live test budget còn tối đa 26 attempts và khoảng 0.4831544 USD reservation theo ledger.

Không có kết quả phân tích model để đánh giá chất lượng A–D. E/refusal, reference validation,
ownership/idempotency/quota dùng offline provider trong targeted tests. F prompt-injection và G
HTTP transport faults cần regression tests thêm. Chưa benchmark hoặc statistical accuracy study.

Browser plugin setup bị chặn import node:process trong Node runtime. Skill gate trả GATE OFF do
chưa có skill build state. Skill CLI đã render screenshot 1440x900 và 390px, ảnh được kiểm tra
trực tiếp, landing không có overflow thấy được. Browser interaction QA và Sandbox screenshot còn pending.
Health live/ready và OpenAPI đã kiểm tra trả 200 với database thật. Provision re-run pass.
