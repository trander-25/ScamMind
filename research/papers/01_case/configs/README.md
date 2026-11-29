# configs

- **Mục đích:** Tách cấu hình tham chiếu paper và runtime.
- **Phạm vi:** paper_reference.yaml không runnable; offline.yaml chỉ nhận fake/memory/async_batch.
- **Được đặt:** Models/prompt version/paths/session limits/replies/batch options được validate.
- **Không đặt:** API secrets hoặc default implementation gọi là paper parameter.
- **Phụ thuộc:** RuntimeConfiguration dùng shared ModelConfiguration; paths theo config directory.
- **Mở rộng:** Đổi settings cùng docs/tests; không tự thay vendor model. Summary cap null vì paper không nêu.

