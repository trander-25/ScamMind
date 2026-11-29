# experimental

- **Mục đích:** Dự trữ kết hợp nghiên cứu phục vụ thực nghiệm.
- **Phạm vi:** Chưa có experiment runner.
- **Được đặt:** Config-driven composition của paper adapters, capabilities và baselines.
- **Không đặt:** Sản phẩm production hoặc sao chép method vào runner.
- **Phụ thuộc:** Có thể gọi paper public adapters, không để papers phụ thuộc ngược.
- **Mở rộng:** Khi có experiment, ghi config snapshot/run record và compare protocol; không benchmark mặc định.

