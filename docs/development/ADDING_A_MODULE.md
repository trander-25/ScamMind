# Adding a module

Trước tiên xác nhận trách nhiệm mới không thuộc module đang có. Chọn layer theo
[dependency rules](../architecture/DEPENDENCY_RULES.md), mô tả input/output và caller thực tế.
Nếu nhiệm vụ chưa rõ, ghi roadmap thay vì tạo abstraction hoặc Python package rỗng.

1. Tạo README nêu mục đích, phạm vi, nội dung được/không được đặt, dependency và cách mở rộng.
2. Nếu cần installable Python package, tạo pyproject, `src/<unique_import_root>`, code có type
   hints và `py.typed`; chỉ export public surface cần dùng. Không tạo package chỉ có placeholder.
3. Thêm đường dẫn cụ thể vào `tool.uv.workspace.members`; khai báo dependency và workspace
   source tại consumer. Không dùng glob bắt cả directory dự trữ/template.
4. Với paper, clone template và cập nhật registry trước; không import implementation paper khác.
5. Inject infrastructure qua protocol; không đưa vendor SDK vào business logic. Chỉ thêm
   abstraction dùng chung khi có trách nhiệm ổn định và use case đã chứng minh.
6. Cập nhật module docs, INDEX và structure/ADR khi liên quan; chạy `uv lock`, sync và kiểm tra
   tối thiểu cho package/caller. Cập nhật mypy files, pytest paths và boundary tests nếu cần.

Promotion từ paper thành capability là quy trình khác, có evaluation và ADR; không chỉ đổi
đường dẫn code. Xem [Paper integration guide](../research/PAPER_INTEGRATION_GUIDE.md).
