# artifacts

- **Mục đích:** Chỉ mục outputs khi có experiment.
- **Phạm vi:** Demo hiện stdout/in-memory, không có research measurements được ghi ở đây.
- **Được đặt:** Instructions/run references/checksums, payloads ngoài Git.
- **Không đặt:** Weights/dataset/PII/secrets hoặc score bịa.
- **Phụ thuộc:** Gắn run config/provenance; không runtime dependency.
- **Mở rộng:** Payloads bị ignore, chỉ summary được review mới đưa vào Git; không gọi fixture artifact là reproduction.

