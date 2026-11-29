# data

- **Mục đích:** Định nghĩa vòng đời dữ liệu nghiên cứu.
- **Phạm vi:** Chỉ cấu trúc và policy; chưa có dataset.
- **Được đặt:** Manifests và hướng dẫn raw/processed/synthetic/golden.
- **Không đặt:** Secrets, PII hoặc dataset lớn trong Git.
- **Phụ thuộc:** Pipeline dùng manifest, không tự suy diễn nội dung từ tên thư mục.
- **Mở rộng:** Xác minh nguồn/license, version/checksum, preprocessing và leakage trước ingest.

