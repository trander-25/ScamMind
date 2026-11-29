# artifacts

- **Mục đích:** Hướng dẫn lưu outputs của reproduction.
- **Phạm vi:** Chưa có output; payload không nên vào Git.
- **Được đặt:** Run artifact references, checksums và instructions.
- **Không đặt:** Model weights, PII, secrets hoặc output lớn commit mặc định.
- **Phụ thuộc:** Liên kết run record, config và dataset manifest.
- **Mở rộng:** Lưu ngoài Git, chỉ đưa summary được review; không xem artifact tồn tại là reproduction success.

