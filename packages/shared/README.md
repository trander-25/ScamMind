# shared

- **Mục đích:** Dự trữ infrastructure trung lập khi xuất hiện nhu cầu thực tế.
- **Phạm vi:** Chưa có code hoặc pyproject; tránh generic utility layer sớm.
- **Được đặt:** Utilities kỹ thuật ổn định, không mang semantics một paper hay sản phẩm.
- **Không đặt:** Method research, risk policy, duplicate helper hoặc module giả.
- **Phụ thuộc:** Có thể dùng contracts; không research, capabilities, pipelines hoặc apps.
- **Mở rộng:** Chứng minh use case trước, chọn module cụ thể, chỉ tạo package lúc có implementation.

