# Limitations và blockers

## Tác giả thừa nhận / research scope

Paper p.17 nêu dữ liệu Korean prosecutor impersonation, phạm vi scenario hẹp, chưa có multimodal
reasoning; affective cues, latency và UI còn cần nghiên cứu. CSED mô phỏng trong lab không đo
financial loss, hành vi dài hạn, mobile performance hoặc gian lận thanh toán Việt Nam. Việc chọn
trước predictions chính xác, authority/audio cues, 30 người/nhóm và study awareness hạn chế
khả năng khái quát hóa.

## Missing resources

CSID Drive yêu cầu đăng nhập; chưa có task_SA_train/dev/test, số mẫu/format/seed thực tế hoặc bằng
chứng case leakage. Thiếu original aligned SBS, error variance, raw expert labels, human judge
ratings, participant data, checkpoints, actual settings và version pins. Source không có LICENSE;
không copy hoặc chạy original training. Ba Law&Order samples (3/8/3 records) không thay full CSID;
không tạo synthetic replacement.

## Implementation assumptions

Các lựa chọn local được trace gồm strict JSON, canonical aliases, required scam fields, read-only
loaders, ID-based evaluation, invalid coverage, taxonomy E.5, explicit-SD residual và alternative
independence profile, balanced uncorrected ANOVA, fake responses, scripted scores, prompt paths
và defensive export. JSON Schema không biểu diễn hết Pydantic cross-field validators. Research
label chưa calibrated; reviewed refs không phải verified claim attribution. Các phép thống kê
undefined bị reject hoặc trả null, không tự điền số.

## Chưa tái hiện

Chưa có real inference, training, model benchmark, human judge/red teaming/cognitive experiment,
exact author SR, GG/bootstrap/Tukey, production/on-device deployment, mobile monitoring hoặc
cross-paper pipeline. Training có validated config/dry-run, **chưa execution backend**. Không gọi
interface/config là trainer. Optional GPU stack chưa kiểm compatibility; SciPy chỉ chạy các ví dụ
thống kê nhỏ. Archive bảng paper không phải local experimental replication.

## Live evaluation gate

Lấy authorized resources và xác minh quyền dùng; giải quyết paper/code hyperparameters; kiểm
split/leakage; pin model/prompt/decoding/judge versions; định nghĩa invalid/FP/FN policy; review
budget/privacy/telemetry; calibrate judge với humans và ghi run manifest. Khi thiếu resources,
có thể đề xuất thực nghiệm mới có nhãn rõ, không gọi là exact reproduction. Không tự mở bước này.
