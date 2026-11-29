# manifests

- **Mục đích:** Lưu metadata và lineage của dữ liệu.
- **Phạm vi:** Chưa có dataset nên chưa áp đặt executable manifest schema.
- **Được đặt:** Nguồn, license, version/checksum, transforms, splits và storage references.
- **Không đặt:** Raw records, credentials hoặc dataset download ngầm.
- **Phụ thuộc:** Được loader/evaluation đọc khi có, không import pipeline implementation.
- **Mở rộng:** Dùng reproducibility policy; tạo schema tối thiểu khi dataset đầu tiên có thật.

