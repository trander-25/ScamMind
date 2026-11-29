# Experimental setup của tác giả

Nguồn §V pp.4–5, Fig.4 p.6, kết quả ở §VI pp.5–6. Đây là mô tả **paper procedure**, không phải
những experiment đã được chạy tại repository.

## Pre-production

Expert human raters vốn review payment accounts được train thêm curated policies/guidelines
về interview safety/quality. Handcrafted conversations đi qua human review, feedback analysis
và system refinement cho đến khi benchmarks đạt và flagged issues được xử lý (Fig.4). Không
public benchmark values/pass criteria theo policy, không biết số vòng iteration.

Structured Evals kiểm curated adversarial prompts từ central safety teams và contextual
examples tự xây; Red Teaming dùng human experts đóng bad actors tìm unknown vulnerabilities.
Hai hoạt động bổ sung nhau, không thể thay bằng vài keyword tests rồi gọi đã red-team CASE.
Quality/utility do trained humans score sample conversations theo detailed guidelines.

Golden transcripts + corresponding structured labels dùng đánh giá binary scam và multiclass
MO. Golden examples cũng được dùng cho schema-guided ICL. Không có split/overlap disclosure,
nên không được mặc định ICL/train và test hoàn toàn tách biệt hoặc hoàn toàn trùng nhau.

## Production rollout và monitoring

Gradual rollout ban đầu manual review tỷ lệ cao tạo real-world baseline, sau đó steady-state
autoraters đánh mọi conversation. Human review một statistically significant sample; Fig.4 gọi
stratified sample. Compare/calibrate auto/human để tìm gap/new issues. Không nêu cadence,
sampling weights, confidence level, judge model, prompt hoặc agreement target.

Production results từ partial rollout, extrapolate full-scale khi phù hợp. Safety có khoảng
3,600 samples, extractor 3,000 live conversations; count quality/utility riêng không nêu.
Business impact là augment existing enforcement signals; §VI-B gọi 21% recall uplift projected,
không có randomized experiment design, counterfactual totals hoặc financial-loss reduction.

## Repository procedure — EXTENSION

Offline demo chạy script fixture → interview → stored transcript → explicit async batch →
validated intelligence → memory store/export. Unit tests kiểm contracts/branches/call ordering,
không thay thế structured adversarial evals/human labels/model benchmark. Experiment config và
report schema chuẩn bị cho lần chạy tương lai, không tạo autorater/human score giả.
Checklist trước live evaluation nằm trong [IMPLEMENTATION_STATUS](IMPLEMENTATION_STATUS.md).
