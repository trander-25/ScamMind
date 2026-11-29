# configs

- **Mục đích:** Lưu configuration tường minh theo trách nhiệm.
- **Phạm vi:** Chỉ configs/models/fake.yaml là config chạy được hiện tại.
- **Được đặt:** Model config, pipeline/experiment config sau khi có schema.
- **Không đặt:** Secrets, algorithm implementation hoặc options không có consumer.
- **Phụ thuộc:** Config theo schema của consumer; consumer validate trước dùng.
- **Mở rộng:** Theo CONFIGURATION_GUIDE; không có include/env interpolation hoặc generic loader mặc định.

