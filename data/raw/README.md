# raw

- **Mục đích:** Vị trí local data nguyên bản, không Git-track payload.
- **Phạm vi:** Chưa có dữ liệu.
- **Được đặt:** Tài nguyên có quyền sử dụng, có manifest và access controls phù hợp.
- **Không đặt:** Dataset không nguồn, secret hoặc file nhạy cảm được commit.
- **Phụ thuộc:** Tham chiếu manifest; không chỉnh nội dung gốc để phục vụ downstream.
- **Mở rộng:** Ingest chỉ khi được yêu cầu; lưu checksum và giữ nguyên source.

