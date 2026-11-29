# Reproduction guide — chưa có executable method

## REPRODUCTION_GUIDE

Điền prerequisites, source/version, dataset manifest, environment, exact commands, config và
expected artifacts sau khi method có thật. Không tạo lệnh giả hoặc hướng dẫn gọi API chưa có.
Mỗi run lưu commit/dirty state, lock hash, model/prompt/schema revisions, resolved config, data
split/checksum, seeds, budget, timestamp và artifacts theo reproducibility policy.

## PAPER_RESULTS — paper-reported results

Chưa trích xuất số liệu. Khi có, ghi metric, setting, value, source version và Table/Figure/Page.
Không sao chép số từ nguồn không kiểm tra hoặc bỏ điều kiện đo.

## OUR_RESULTS — our experimental results

Chưa chạy experiment. Khi có, ghi run ID, measured value, sample count, uncertainty, config,
dataset/split và evidence path. Nếu không tái lập được, ghi nguyên nhân và fidelity gap.

## EXPECTED_RESULTS và SYNTHETIC_EXAMPLES

Hypothesis chưa đo nằm riêng; fixture minh họa gắn nhãn synthetic. Fake provider output không
phải our experimental result. Implementation assumptions và deviations phải liên kết matrix,
không được dùng để giải thích thành tích như thể đã được tác giả công bố.
