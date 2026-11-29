# Reproducibility policy

Mỗi reproduction phải xác định được nguồn và điều kiện chạy. Lockfile chỉ giải quyết Python
dependency, không bảo đảm model API, GPU kernel hoặc dữ liệu bên ngoài bất biến.

Run record tối thiểu trong paper experiment gồm `run_id`, paper source/version/checksum,
Git commit cùng dirty-state/diff nếu có, Python/uv/dependency lock hash, OS/hardware khi ảnh hưởng,
resolved configuration và checksum, model/provider/version, prompt/schema hashes, dataset manifest,
split IDs, seeds, decoding parameters, timestamp/timezone, budget và artifact locations.
Nếu vendor không cung cấp revision, ghi rõ giới hạn thay vì suy ra determinism từ seed.

Dataset manifest ghi source/license/access conditions, version/checksum, transformations,
anonymization, split construction, leakage controls và storage location ngoài Git khi cần.
Không commit hội thoại có PII, dữ liệu lớn, credentials hoặc model weights. Synthetic data
phải có generator/version/seed và nhãn synthetic, không trộn với real-world gold test set.

Paper-reported và our results ở hai bảng riêng. Baseline và extension dùng run/config IDs khác,
giữ original reproduction để so sánh. Chỉ ghi reproduced khi mục tiêu, procedure, độ lệch và
verification đã được mô tả; không dựa riêng vào việc code chạy không lỗi.

Phase 0 chỉ có lockfile, config fake, schema export và test offline. Chưa có experiment runner,
run manifest schema, dataset hay model artifacts. Template mô tả thông tin cần ghi, không có
MLflow/database được cài sẵn. Chọn công cụ lưu run khi có experiment thực tế.
