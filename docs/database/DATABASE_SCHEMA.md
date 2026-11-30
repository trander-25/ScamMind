# State additions — ADR-0015

Không đổi schema SQL/tạo bảng tài chính/provision/reset. Existing state JSON thêm optional
input.partner_context, Intelligence.cognitive_context/clarification fields,
Decision.intervention_required/intervention_strategy và State.operational_metrics.
Outcome có session từ Mock Partner ghi JSON note có source/payment_owner/status qua task hiện
có; không là payment ledger. Accounts/balances/recipient signals/policies chỉ synthetic fixtures
server, không SQL. Normal/quick screen không tạo AI session; receipt có hạn ở browser.
SQL persistence code thực giữ nguyên nhưng revision này chưa xác minh connectivity/roundtrip.


# PostgreSQL schema v1 và provisioning

Hardening ADR-0010 giữ bảng v1, không xóa hoặc tái tạo dữ liệu. JSON state thêm processing và
nullable amount, context coverage optional để tương thích snapshots cũ. Session row được khóa khi
claim/recovery/delete; input checkpoint ghi trước paid calls. Save kiểm tra revision và running request.
Scopes/quota/usage reservation chung transaction. `failed_unknown_usage` giữ concurrency lease và
conservative cost; `rejected` giải phóng concurrency sau provider reject. Token usage completed được lưu.
Global concurrency dùng counter row inflight-lock và live usage leases. Physical purge batch 100/phút
đã implement, usage giữ accounting và anonymize session_id khi xóa. Counter housekeeping còn pending.
Store.connect chuẩn hóa sslrootcert theo certifi trên host và cấu hình connection/statement/lock timeout.

Đã xác minh PostgreSQL 17, TiDB Cloud Starter with PostgreSQL compatibility. SQLAlchemy 2 và
psycopg binary dùng TLS verify-full với CA certifi. Đây là lựa chọn theo server thực tế.

| Bảng | Trách nhiệm |
| --- | --- |
| scam_sessions | UUID primary key, owner token SHA256 hash, revision, expiry, state JSON |
| scam_requests | session/request composite string key, fingerprint, running/complete, cached response |
| scam_counters | Atomic bounded call/cost increments, daily/live/user/IP scopes |
| llm_usage | Reservation per attempt, timestamp, model, input/output usage, reserved/estimated cost |

Logical messages/transaction/evidence/reports/assessments/interventions/outcome/agent_runs nằm trong
state JSON. Request/usage session IDs có index. Chưa có database FK, cascade được thực hiện trong
Store.remove transaction. JSON dùng generic SQLAlchemy JSON để tương thích PostgreSQL compatibility.
Revision nằm ở column để claim atomic; input snapshot checkpoint trước inference và snapshot kết quả
được cập nhật atomic khi xử lý kết thúc.

`scripts/provision_product.py` tạo scammind nếu thiếu, role mới mật khẩu random, grants CONNECT,
schema USAGE và table SELECT/INSERT/UPDATE/DELETE. Không cấp global admin. Runtime không tạo schema.
Bootstrap dùng quyền admin riêng. Existing configured runtime được verify và giữ nguyên password.
Chưa hỗ trợ incremental ALTER migration sau schema v1. Mọi thay đổi schema tiếp theo cần migration
versioned và review tương thích, create_all hiện chỉ dùng bootstrap bảng mới.

Expiry chặn truy cập sau retention_days. Process maintenance purge expired sessions mỗi phút.
User delete xóa state/replay ngay, usage giữ số liệu chi phí đã anonymize để ngăn quota reset.
Counters hiện chưa có housekeeping. Runtime login cloud cần tenant prefix trong username, role SQL
vẫn là scammind_runtime. Local .env giữ runtime URI riêng, không in secrets trong logs.
