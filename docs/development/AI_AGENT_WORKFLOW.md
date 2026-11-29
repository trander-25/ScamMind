# AI agent workflow

## Trước khi sửa

Đọc root AGENTS và INDEX, scope task rồi chọn tài liệu/module liên quan. Đọc nested AGENTS nếu
có; không cần quét mọi paper. Kiểm tra Git status, public exports, contracts, tests, config và
implementation hiện có để tái sử dụng. Ghi nhận docs bị tác động và điều chưa chắc chắn.

## Trong khi sửa

Thực hiện thay đổi nhỏ có thể review; bám dependency rules và trạng thái phase. Không tự
chuyển Phase 1, cài SDK hoặc tạo implementation giả để lấp cấu trúc. Với paper, yêu cầu nào
chưa có source locator phải được phân loại và ghi assumption; không tự biến suy đoán thành
EXPLICIT. Dùng provider được inject và fake trong test. Không gọi API/model thật mặc định.

Documentation synchronization là một phần của thay đổi code, không phải việc tùy chọn sau
khi hoàn thành. Khi public interface thay đổi, kiểm tra caller/config/schema docs cùng lúc;
chỉ update tài liệu liên quan. Việc thêm process mới cần lợi ích thực tế, không tạo workflow
framework chỉ để dự đoán nhu cầu.

## Trước khi kết thúc

Đối chiếu implementation với docs và status. Chạy checks phù hợp, ghi lệnh/kết quả thật; kiểm
tra diff và file phát sinh. Báo file quan trọng, test đã chạy/chưa chạy, assumptions, limitations
và outstanding tasks. Đề xuất bước tiếp theo đúng phase. Không ghi test pass, benchmark result
hoặc reproduction complete khi chưa có evidence.

Phase 0 có foundation report; Phase 1 CASE có package implementation status và traceability.
Không tự mở live evaluation hoặc product integration khi task chỉ cho offline implementation.
Quy tắc đầy đủ có hiệu lực tại [AGENTS.md](../../AGENTS.md).
