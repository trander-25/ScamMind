# scripts

- **Mục đích:** Tooling mỏng phục vụ development.
- **Phạm vi:** offline_smoke.py và export_schemas.py là CLI hiện có.
- **Được đặt:** Composition minh họa/config validation/schema export.
- **Không đặt:** Business logic, hidden API calls, generic runner trước nhu cầu.
- **Phụ thuộc:** Import public packages; PyYAML là dev tool dependency.
- **Mở rộng:** Thêm script khi thao tác có thật, có --help và tài liệu lệnh.

## Đối chiếu giao diện TechDay

Khởi động app bằng `./scripts/start_product.ps1`. Cài bộ công cụ kiểm tra cục bộ và thu ảnh với Playwright MCP.

```powershell
npm install --prefix local/techday-tools @playwright/mcp@0.0.86 @modelcontextprotocol/sdk@1.32.2
node scripts/techday_visual_audit.cjs reference
node scripts/techday_visual_audit.cjs candidate
```

`before` dùng để lưu baseline local trước khi chỉnh UI. Mỗi chế độ ghi ảnh viewport, ảnh toàn trang và `observations.json` ở `local/techday-audit/<mode>/`. Dùng `SCAMMIND_CHROME_PATH` để trỏ tới Chrome khác. MCP Browser dùng hồ sơ cô lập. [Design system và ảnh](../design-reference/momo-techday-2026/DESIGN.md)

## Kiểm tra trải nghiệm giám khảo

`node scripts/product_frontend_review.cjs` kiểm tra bốn trang, bảy scenario, Phone Simulator,
error/recovery, chat và responsive bằng fixture API trong browser riêng. Output ở
`local/judge-review/` gồm report.json và screenshot. Cần `playwright-core` ở local/ui-check
và Chrome cục bộ.

`node scripts/product_browser_smoke.cjs` chạy lifecycle với API/PostgreSQL thật, dùng tường
trình tổng hợp và xóa sau khi kiểm tra. Script chặn các route có thể tạo inference.
[Kết quả](../docs/validation/JUDGE_EXPERIENCE_REVIEW.md)

