# golden

- **Mục đích:** Dự trữ curated evaluation data có kiểm soát.
- **Phạm vi:** Chưa có golden set.
- **Được đặt:** Dataset đã được chọn, review/label policy và freeze version.
- **Không đặt:** Training data tái sử dụng làm test hoặc PII được commit.
- **Phụ thuộc:** Dùng manifest/split/license; không tuning trên labels test.
- **Mở rộng:** Định nghĩa sampling/adjudication và bảo vệ leakage trước tạo set.

