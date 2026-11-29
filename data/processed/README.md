# processed

- **Mục đích:** Vị trí local dữ liệu biến đổi có lineage.
- **Phạm vi:** Chưa có preprocessing hoặc payload.
- **Được đặt:** Outputs tái tạo được từ raw + transformation/config/version.
- **Không đặt:** Dữ liệu sửa thủ công mất provenance hoặc payload commit mặc định.
- **Phụ thuộc:** Dựa trên raw manifest và preprocessing implementation đã version.
- **Mở rộng:** Ghi transformations, hashes và split ownership trước khi tạo outputs.

