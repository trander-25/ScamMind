# tests

- **Mục đích:** Unit/integration verification liên quan CASE.
- **Phạm vi:** Schema, branch/termination, parallel orchestration, fake pipeline/failures và metric counts.
- **Được đặt:** Synthetic, offline tests collect qua explicit path.
- **Không đặt:** Live APIs, full benchmarks, downloads/training hoặc tests không liên quan.
- **Phụ thuộc:** Public CASE modules và shared FakeLLMProvider; không sửa provider để phục vụ test.
- **Mở rộng:** Chạy pytest research/papers/01_case/tests qua uv --package; update traceability với test IDs.

