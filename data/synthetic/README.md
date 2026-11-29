# synthetic

- **Mục đích:** Vị trí local dữ liệu sinh có nhãn synthetic.
- **Phạm vi:** Chưa có synthetic dataset; test fixtures nhỏ nằm trong tests.
- **Được đặt:** Outputs có generator/version/seed và điều kiện tạo rõ.
- **Không đặt:** Synthetic examples được gọi là real-world gold hoặc kết quả đo.
- **Phụ thuộc:** Phụ thuộc generator/config/manifest cụ thể, không tự là ground truth.
- **Mở rộng:** Ghi nhãn mọi record, tách test set thật và review contamination.

