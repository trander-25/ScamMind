# CASE Phase 1 — offline implementation và bước còn lại

Phase 1 được người dùng yêu cầu và hoàn tất trong phạm vi **offline architectural reproduction**.
Package nằm tại [research/papers/01_case](../../research/papers/01_case/README.md), source PDF v2
được pin hash; không tự dùng bản khác thay PDF. Experimental reproduction chưa chạy.

## Đã hoàn tất

Full-paper reading/visual review; source metadata; detailed research docs; technical spec/
traceability; partial published schema/Pydantic/JSON Schema; Generator/Safety parallel adapters,
deterministic Decision Logic, sessions/transcripts, schema-guided ICL extraction, memory stores/
async batch/export; synthetic demo/tests; quantitative evaluation contracts và paper results archive.
Trạng thái/test evidence tại [implementation report](../../research/papers/01_case/docs/IMPLEMENTATION_STATUS.md).

## Gaps và nhiệm vụ tiếp theo

Original prompts/golden data/full schema/rubrics/internal enforcement không được cung cấp. Không
được đổi status offline complete thành experimental reproduced hoặc hiệu quả bằng Google.
Khi có nhiệm vụ live evaluation riêng: xác minh model API/revision và budget; chọn nguồn dữ liệu
hợp lệ, annotation/split/leakage protocol; version prompts/schema/config; đánh giá classification
trước và subjective metrics bằng validated human/judge procedure. Báo deviations/uncertainty.

Sau đó mới cân nhắc experimental combinations hoặc capability promotion có evaluation/ADR.
Product Full/Partial/No Context chỉ có phân tích ứng dụng, chưa sửa pipeline. Không tự mở live,
paper khác, training hoặc product phase khi kết thúc task này.
