# Testing policy

## Mục tiêu và mức kiểm tra

Kiểm tra tối thiểu nhưng có ý nghĩa: xác nhận invariants, error paths và boundary hành vi có
nguy cơ sai. Không viết test chỉ chứng minh một getter trả đúng field đã gán hoặc tạo test cho
mọi README. Phase 0 có shared contracts ảnh hưởng mọi consumer nên chạy trọn foundation suite
nhỏ tại root là hợp lý.

| Thay đổi | Kiểm tra phù hợp |
| --- | --- |
| Text/docs thuần | Đọc diff, kiểm tra link cục bộ; không cần chạy model tests |
| Validator/schema | Unit tests invalid/valid, JSON round-trip/schema, caller liên quan, mypy |
| Provider behavior | Async tests FIFO, structured validation, exhaustion, identity, DI |
| Config/packaging | YAML validation, lock check, imports, offline smoke |
| Shared boundary | Foundation suite và dependency tests của packages đang có code |
| Paper mới | Test nhỏ trong paper theo traceability; chỉ collect đường dẫn được yêu cầu |

## Chính sách chạy

Root `pytest` chỉ collect `tests/`. `pytest-asyncio` dùng strict mode; async test phải có marker
`pytest.mark.asyncio`. Dùng fake scripted responses; không gọi model thật, tải dataset, chạy
benchmark, train, fine-tune, load test hoặc costly E2E mặc định. Không có autoload plugin model
hoặc live test trong Phase 0. Sự hiện diện của async method không chứng minh network scheduling.

Với sửa nhỏ, chạy test file liên quan trước. Chỉ mở rộng khi shared contracts, nhiều module
hoặc hành vi quan trọng bị tác động; tránh chạy full research suite cho mỗi thay đổi.
Lệnh foundation: `uv run --locked pytest`; lint, format, type check theo development guide.

## Báo cáo

Chỉ ghi pass sau khi thực chạy; lưu lệnh, số tests, kết quả và giới hạn vào task report khi
cần. Phân biệt unit verification với research metrics. Skip phải có lý do, không thay thế
cho một test fail. Synthetic fixtures không được gọi là real-world evaluation.
Không đo coverage hoặc cài test tooling bổ sung nếu chưa có quyết định cần thiết.
