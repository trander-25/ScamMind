# Khởi chạy và demo

Tại root repository trong PowerShell

```powershell
uv sync --locked --extra product
$env:PYTHONPATH='.'
uv run --locked --extra product python scripts/provision_product.py
./scripts/start_product.ps1
```

`.env` chứa DATABASE_BOOTSTRAP_URL, DATABASE_URL runtime và DEEPSEEK_API_KEY. File được ignore.
Lần provisioning đã tạo database/role/bảng. Re-run hiện verify runtime nếu .env đã có PostgreSQL URL.
Store.connect chọn CA certifi theo host, giữ sslmode=verify-full. Bootstrap script cũng dùng CA bundle.

Mở http://127.0.0.1:8080, Swagger http://127.0.0.1:8080/docs. Chọn Personal hoặc Sandbox.
Trang **Báo cáo** lưu tường trình dạng văn bản trong phiên. Xem [demo frontend](../architecture/FRONTEND.md) để chạy ba kịch bản và mở bằng chứng.
Scenario selector chỉ điền input. Người demo có thể sửa dữ liệu rồi đồng ý AI processing và gửi.
Quick replies gửi actual message turn. Panel bên phải hiển thị actual state, evidence và timeline.
Kết thúc/refuse không cần inference mới. Xóa phiên gọi DELETE thực tế.

```powershell
uv run --locked --extra product pytest tests/test_product.py tests/test_product_hardening.py -q
uv run --locked --extra product mypy pipelines/scammind apps/api scripts/provision_product.py scripts/product_smoke.py --follow-imports silent
uv run --locked ruff check pipelines/scammind apps/api scripts/provision_product.py scripts/product_smoke.py tests/test_product.py
```

Đợt live smoke mở rộng đã dùng hết phạm vi 12 calls mới được chọn cho thay đổi này. Không chạy
thêm API tự động. Phải xác nhận ngân sách mới trước khi mở đợt validation khác. Script chỉ chạy có chủ đích
và trong quota, không dùng làm startup health check. Sau khi xác minh ngân sách, có thể chạy `uv run --locked --extra product python scripts/product_smoke.py`.
Script bật live-test cap trong process, ledger lifetime giữ qua các lần chạy. Không tự reset cap.
Report local/live_smoke.json giữ synthetic results và usage. .env LIVE_TEST_ENABLED mặc định false.

Native production guide tại [NATIVE_DEPLOYMENT.md](NATIVE_DEPLOYMENT.md). Chạy trực tiếp bằng
`scripts/start_product.ps1`, một worker. Environment local hiện APP_ENV=production. Public hosting,
HTTPS và backup/restore còn chưa xác minh. `.env` giữ bootstrap credentials riêng với runtime DSN,
process service trên server chỉ nên nhận runtime environment. Đọc production readiness review
trước public release. Source packaging dùng allowlist native, loại credentials và local assets.
