# Evaluation policy

Product refocus 2026-11-30: [Cognitive evaluation proposal](COGNITIVE_DEFENSE_EVALUATION.md)
định nghĩa USP metrics và human-study gates, chưa chạy. Source/build/screenshots không phải
experimental validation; không mở live judge/benchmark hoặc test suite trong lượt này.

Evaluation tách khỏi method để tránh tự đánh giá theo assumptions có lợi cho implementation.
Trước mỗi experiment, định nghĩa task, unit of analysis, target labels, split, baseline, metrics,
budget và tiêu chí so sánh. Paper khác nhiệm vụ/dataset không thể so sánh trực tiếp chỉ bằng
một score tổng hợp. Phase 0 không định nghĩa scam taxonomy hoặc threshold risk chung.

Giữ dữ liệu train/development/test tách biệt ở mức conversation/person/source thích hợp;
ghi cách deduplicate và ngăn leakage. Model/prompt selection không dùng test labels. Với
early-conversation tasks, cấm dùng future turns không có ở thời điểm dự đoán. Các chế độ
Full/Partial/No Context cần được operationalize trước khi đo; không tự diễn giải missing input
thành low risk.

Metrics phải có định nghĩa, denominator, averaging và cách xử lý missing/invalid/abstain outputs.
Báo số mẫu, error counts, uncertainty hoặc repeated-run variance khi phù hợp; phân tích false
positives/negatives và điều kiện dữ liệu thay vì chỉ một điểm trung bình. Latency/cost cần budget
và measurement protocol, không lấy ước lượng làm số đo. Human/LLM judge cần rubric, versions
và bias/consistency checks; không cài judge mặc định.

Reports phải liên kết run IDs, manifest/config, baseline, source version, deviations và hạn chế.
Tách paper-reported, our measured, expected và synthetic results. Kết quả không đạt paper vẫn
có giá trị nếu điều kiện minh bạch. Không phát minh số liệu hoặc ghi benchmark pass từ unit tests.

Trong Phase 0 chỉ chạy contracts/provider/config verification. Benchmark, live model evaluation,
dataset download, user study và training chỉ thực hiện khi nhiệm vụ tương lai cho phép và đã
xác định phạm vi/budget. Không có metrics/evaluator implementation được tạo sớm.
