# tests

- **Mục đích:** Kiểm tra foundation offline, nhỏ và có ý nghĩa.
- **Phạm vi:** Contract invariants, provider behavior, config và hai package boundaries.
- **Được đặt:** Unit tests/synthetic fixtures không cần secrets hoặc network.
- **Không đặt:** Benchmark, dataset download, live LLM call, training hoặc app giả.
- **Phụ thuộc:** Import public packages; boundary tests đọc source bằng AST.
- **Mở rộng:** Chạy test liên quan trước; shared changes có thể chạy suite nhỏ này. Paper tests tương lai ở paper riêng.

