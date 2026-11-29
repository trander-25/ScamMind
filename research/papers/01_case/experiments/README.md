# experiments

- **Mục đích:** Tách tri thức paper và thí nghiệm hiện tại.
- **Phạm vi:** paper_reported.yaml chỉ lưu source results; offline_evaluation.yaml là specification, không live runner.
- **Được đặt:** Metrics/source/sample/measurement-vs-projection và future run instructions.
- **Không đặt:** Trộn numbers paper vào current implementation scores hoặc autorater giả.
- **Phụ thuộc:** Theo EVALUATION_METRICS/PAPER_RESULTS; evaluator exact-match không gọi LLM.
- **Mở rộng:** Khi live task được giao, lưu run record/config/data/prompt/schema hashes và model deviations.

