# Repository audit ngày 2026-11-29

Checkout ban đầu nằm trên `main`, chưa có commit. Toàn bộ foundation/research là untracked.
Không reset hoặc di chuyển code đã có. Python 3.12 uv workspace chứa contracts/providers,
CASE, SCRIPTMIND, PreScam và Multi-Level Alignment. APP domain là documentation.
`apps/api`, `apps/web`, `pipelines/scammind` ban đầu chỉ có README.

Shared `LLMProvider` có generate/generate_structured và ModelRequest/ModelResponse. Product
DeepSeekGateway thực thi interface này. Token usage là trách nhiệm product ledger vì contract
foundation không có field usage. Runtime không import research implementation.

Dependency product được thêm qua optional extra `product`, giữ research dependencies riêng.
Frontend sử dụng HTML/CSS/JavaScript được FastAPI phục vụ cùng origin. Lựa chọn giảm build/deploy
dependencies cho hai luồng demo, browser dùng API thật. Framework frontend chưa được thêm.

FraudRecon được thu dưới research riêng, pin commit, chỉ source/docs nhỏ. Không tải dataset/model.
Không có LICENSE ở root upstream. Code upstream không được đưa vào runtime hoặc submission.

Database được xác minh là PostgreSQL 17 trên TiDB Cloud Starter compatibility, dùng psycopg
và SQLAlchemy. CA bundle certifi cần thiết trên Windows. Runtime role cần tenant prefix khi login.

Key đầu trả 401. Key thay thế đã xác thực và 12 live calls thành công. Giao diện, error handling và orchestration có targeted
offline checks. A–D đã chạy 6 lượt, FULL_CONTEXT và legitimate terminal behavior còn partial trong fixtures hiện tại.
