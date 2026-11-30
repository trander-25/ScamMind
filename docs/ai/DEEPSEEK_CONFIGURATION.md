# DeepSeek gateway và giới hạn

Refocus2026-11-30: joint prompt v2.0 và cognitive/intervention guidance EXTENSION, cùng
JointTurn/provider; không extra strategy/intent/judge call. Cognitive fields optional/grounded,
prompt ưu tiên tối đa3 findings ngắn để giữ output budget hiện hữu. Không đổi model/key/DSN hoặc
generation/timeouts/budget. Chưa paid inference hoặc quality/latency validation với prompt mới.
SSE draft lexical-filter và final reconciliation bổ sung; không semantic guarantee.

Hardening runtime dùng inference deadline 35s, turn 85s và whole HTTP request 110s. Max output mặc
định 1536 cho Intelligence và 512 cho Defense. Prompts version 1.1 giới hạn độ dài và chỉ yêu cầu
text evidence. Input gửi theo schema/agent task, giữ evidence đầy đủ trong bound và giảm fields lặp.
SQL budget reserve atomic với global concurrency lease. Provider timeout/cancel giữ conservative
unknown usage. Metadata /models phục vụ readiness cache 60s, không gọi paid inference.
Lượt mở rộng cho phép tối đa 12 calls mới sau mốc 30, giữ trần tiền 0,50 USD. Đã dùng đủ phạm
vi này, không chạy thêm tự động. Chi tiết accounting ở LATENCY_AND_CONTEXT_REVIEW; không reset ledger.

Đối chiếu official docs ngày 2026-11-29 cho model `deepseek-flash`, JSON output và
thinking disabled. Gateway dùng /chat/completions qua HTTPX async; không vendor SDK riêng.
Output được Pydantic validate. Blank/truncated/malformed output fail closed. HTTP 429/5xx
retry tối đa llm_max_retries cho non-streaming, backoff jitter. Streaming không tự retry inference.
Timeout và auth failure được normalize. Joint mode dùng một structured call, message-first JSON
stream với include_usage. Output adapter chỉ bỏ extra metadata có audit; không sửa enum/grounding.
LLM_JOINT_MAX_OUTPUT_TOKENS=2048, LLM_MAX_INPUT_BYTES=262144. Legacy LLM_MAX_INPUT_TOKENS không
còn làm byte guard. Settlement ghi nền sau reservation bền vững, được drain khi shutdown.

https://api-docs.deepseek.com/quick_start/pricing/
https://api-docs.deepseek.com/guides/json_mode/
https://api-docs.deepseek.com/guides/thinking_mode/

Pricing peak cache-miss dùng bảo thủ 0.30 USD/M input, 1.20 USD/M output. Không tính giảm cache
hoặc off-peak. Giá cấu hình qua env. Model request không gửi research repository, secret hoặc reasoning
traces. Prompt version/provenance ghi trong file. Knowledge retrieval hiện chọn guidance theo agent task.

Daily cap mặc định 2000 attempts và 5 USD reservation. Live test lifetime 30 attempts và 0.50 USD.
Reserve theo UTF-8 input byte bound và maximum output tokens trước từng paid attempt, bao gồm retry.
Ledger lưu actual usage nếu có; counter giữ reservation, không refund. Timeout/auth errors không có
usage vẫn giữ reservation. Per-process semaphore và SQL global leases cùng bảo vệ concurrency.
Hiện native runtime dùng một worker. Atomic SQL cost counters dùng chung qua restart/workers.

Write limits hiện per-session/visitor 60/min qua nhiều sessions và IP 600/min. Native một worker
mặc định dùng memory limiter 20.000 keys, reset khi restart; database backend là lựa chọn khác.
Quota tiền và global inference concurrency luôn nằm trong SQL.
Reverse proxy phải giới hạn IP và requests/body ngoài application để chống session creation abuse.
Estimated cost là accounting theo cấu hình, không bảo đảm invoice provider.

Tham khảo [ADR-0013](../decisions/0013-joint-streaming-long-context.md) và
[review thực tế](../validation/LATENCY_AND_CONTEXT_REVIEW.md) cho timings, failures và giới hạn.

## VPS/chat current profile

Theo ADR-0014: prompt v1.2, cache immutable system prefix/schema, 6 concurrent inference,
SQL pool3+2, một worker. suggested_questions sinh cùng response, không thêm model call riêng.
Timeline ghi reserve_seconds/provider_seconds/input_bytes và token/cache-hit counts nếu provider
thực sự gửi usage. Không lấy bytes làm tokenizer, không coi estimated_cost là invoice.
Xem [VPS review](../validation/VPS_DEMO_REVIEW.md) cho failures, rechecks và budget đợt mới.
