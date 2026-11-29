# ADR-0010 — Product runtime hardening

Status Accepted cho phạm vi rà soát ngày 2026-11-29. Người dùng yêu cầu AI/storage thật, kiểm tra
độ ổn định với test nhỏ và chạy trực tiếp trên host. Runtime app production khởi tạo DeepSeekGateway
và PostgreSQL, chặn inject custom provider/store và cấu hình thiếu secret/TLS. Paper runtimes và
fake fixtures trong research/tests có phạm vi riêng, không được import vào app production.

Request claim serialize trên session row, checkpoint lưu input trước inference. State.processing
giữ tình trạng đang xử lý. Request hết lease 120 giây được phục hồi khi owner load session,
replay trả lỗi interruption đã lưu, không phát sinh inference tự động. Save có revision/request
status guard để worker trễ không ghi đè kết quả đã recovery hoặc session đã xóa.

Quota reservation cho các scopes và ledger nằm trong cùng transaction. SQL row lock bảo vệ global
concurrency, ambiguous failure giữ lease bảo thủ và reserved cost. API có full request deadline
110 giây; AI turn deadline 85 giây, mỗi inference 35 giây, DB/pool timeout 5 giây. Cookie visitor
được ký HMAC và kết hợp IP/session limits. Chunked body cap cũng được thực thi. Expired session
purge chạy theo batch 100. Giới hạn được cấu hình; không reset test budget.

Intelligence.context_coverage là field optional để tương thích state cũ. Bốn nhóm purpose/request/
requester/circumstances dùng exact evidence references. Code tính completeness khi coverage có mặt.
Policy v1.1 cho phép kết thúc benign context đủ và không có conflicting facts/risk signals, kể cả
khi model nêu một số câu hỏi không quyết định hành động. Đây là heuristic EXTENSION của dự án.
Transaction.amount mặc định null, giữ số 0 khi caller thực sự cung cấp 0. Assistant messages có
source llm hoặc decision_policy. Không tạo payment amount mặc định từ dữ liệu demo cho Personal.

API thêm owner-scoped request status để UI kiểm tra pending request sau timeout/reload. Token và
request ID giữ trong sessionStorage của tab; payload hội thoại không lưu vào browser storage.
Không tự retry paid inference từ UI. Production safeguards vẫn cần hosting/TLS/backup validation.
