# evaluation

- **Mục đích:** Tách phép đo khỏi phương pháp được đánh giá.
- **Phạm vi:** Chỉ policy và vùng tổ chức trong Phase 0, chưa có benchmark engine.
- **Được đặt:** Benchmark definitions, metric/evaluator code và reports có evidence.
- **Không đặt:** Method implementation hoặc fabricated results.
- **Phụ thuộc:** Dùng public pipeline/method contracts, không apps; method không phụ thuộc ngược runner.
- **Mở rộng:** Đọc docs/research/EVALUATION_POLICY.md; chỉ tạo công cụ khi task/split/metric rõ.

