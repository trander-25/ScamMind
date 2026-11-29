# Experimental setup — chưa có experiment

## MODELS_AND_PARAMETERS

Ghi provider/model/revision, prompt source/hash, temperature, token budget, seed và các tham số
công bố; chỗ paper không nêu ghi UNDISCLOSED sau khi kiểm tra, không tự đặt default như nguồn gốc.
Thông số do dự án chọn nằm trong config extension và assumptions riêng.

## DATASET

Ghi source/version/license, access restrictions, checksum, preprocessing, split, language,
sample count nếu đã xác minh và leakage controls. Chưa có dataset được tải hoặc chấp nhận dùng.

## EXPERIMENTAL_SETUP

Ghi môi trường, dependencies, hardware khi cần, model access, run IDs, budget và procedure.
Phân biệt paper setup và our setup; liệt kê tài nguyên không công bố hoặc không truy cập được
với evidence. Không đánh đồng thiếu quyền truy cập với paper không công bố.

## EVALUATION_METRICS

Định nghĩa task, metric formula, denominator, averaging, xử lý invalid/missing output, baseline
và uncertainty. Chỉ so sánh khi conditions tương thích. Chưa có metric implementation hoặc score.
