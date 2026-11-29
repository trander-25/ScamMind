# evaluators

- **Mục đích:** Dự trữ runners/adapters thực hiện phép đánh giá.
- **Phạm vi:** Chưa có evaluation runner.
- **Được đặt:** Orchestration đánh giá trên public method/pipeline outputs.
- **Không đặt:** Training logic hoặc production route.
- **Phụ thuộc:** Gọi public interfaces/metrics; không import app và tránh phụ thuộc vòng.
- **Mở rộng:** Tạo khi có protocol và manifest thật; live LLM judge không mặc định.

