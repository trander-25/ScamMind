# pipelines

- **Mục đích:** Dự trữ pipeline configuration.
- **Phạm vi:** Chưa có executable schema hoặc pipeline.
- **Được đặt:** Config gắn public pipeline version sau khi triển khai.
- **Không đặt:** Sơ đồ architecture giả làm config chạy được hoặc secrets.
- **Phụ thuộc:** Theo pipeline consumer, không tạo dependency ngược từ packages.
- **Mở rộng:** Chốt pipeline semantics trước thêm YAML/options.

