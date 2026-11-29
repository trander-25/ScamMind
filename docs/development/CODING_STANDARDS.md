# Coding standards

Code dùng Python 3.12, tên tiếng Anh, type hints cho public/private functions. Giữ function
nhỏ và trách nhiệm rõ; dùng standard library trước khi thêm framework. Ruff và strict mypy là
kiểm tra cơ bản. Tài liệu giải thích bằng tiếng Việt; docstring ngắn mô tả contract bằng tiếng
Anh được dùng trong source cho API/tooling.

Public exports tập trung trong `__init__.py`, implementation trong module có nghĩa. Không dùng
wildcard import, sửa sys.path, service locator, global mutable config hoặc tạo client vendor khi
import. Consumer nhận protocol qua tham số; composition root mới chọn adapter và config.

Pydantic models validate boundary input; không dùng `model_construct` để bỏ validation của dữ
liệu ngoài. Reject unknown fields, giữ text gốc nếu dùng offsets. Không thêm metadata dict như
đường vòng cho một schema chưa thiết kế. Error phải chỉ ra điều kiện sai, không kèm raw hội
thoại/secrets. Không catch mọi Exception để trả success hoặc fallback khó quan sát.

Async API dùng `async def`, không block event loop bằng synchronous network client hoặc sleep.
Cancellation phải truyền tới caller; chưa cần retry/concurrency framework trước adapter thật.
Configuration không nằm trong business logic; fixture và fake identifier phải đánh dấu rõ.

Mọi thay đổi public contract cần caller/test/docs đồng bộ; breaking change cần ADR nếu tác động
kiến trúc. Không refactor module ngoài phạm vi. Xem [dependency rules](../architecture/DEPENDENCY_RULES.md).
