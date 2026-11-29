# Kế hoạch product MVP

Master prompt cho phép product integration, provisioning và smoke tests có giới hạn.

| Vùng | Trạng thái |
| --- | --- |
| Audit và FraudRecon source inventory | Implemented |
| PostgreSQL database/runtime role, schema v1 | Verified |
| Typed state, evidence validation, deterministic policy | Implemented, targeted offline verified |
| DeepSeek adapter và durable conservative budget | Implemented, authentication verified; 12 live calls completed |
| API, ownership, revisions, idempotency, deletion | Implemented, targeted offline verified |
| Personal/Sandbox web workflow | Implemented, create/end/reload/delete/mobile lifecycle verified |
| Screenshot OCR/vision | Deferred, chưa có upload endpoint |
| Public deployment | Blocked by missing hosting target |
| A–D live quality acceptance | Live HTTP verified; legitimate FULL_CONTEXT/terminal and injection recheck passed |
| Distributed concurrency leases, physical retention purge | Implemented, targeted verified |

Ưu tiên tiếp theo là thay key hợp lệ và thực hiện targeted live scenarios trong budget còn lại,
sau đó xác minh adaptive interview, false warnings và external evidence handling trên actual output.
