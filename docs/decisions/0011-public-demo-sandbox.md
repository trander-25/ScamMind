# ADR-0011 — Public Demo Sandbox

Ngày 29/11/2026. Status Accepted theo yêu cầu trực tiếp của người dùng.

## Context

Giám khảo và khách truy cập cần tự trải nghiệm website ngay. Bước nhập mã Sandbox trong
production ngăn luồng demo tại màn xác nhận giao dịch.

## Decision

POST /v1/sessions cho phép tạo phiên Personal hoặc Sandbox công khai. Sandbox tiếp tục dùng
cùng API, Engine và database. Các thao tác trên dữ liệu phiên dùng owner token được cấp
khi tạo phiên. Intelligence report vẫn tuân theo mode và partner_consent của phiên.

Hai chế độ dùng chung giới hạn theo signed visitor cookie, IP và ngân sách AI toàn máy chủ.
Giới hạn theo session vẫn áp dụng cho messages. Tạo phiên mới hay đổi scenario tiếp tục
chịu các quota chung. API và frontend loại bỏ bước X-Sandbox-Key. Cấu hình cũ
SANDBOX_API_KEY được BaseSettings bỏ qua theo extra=ignore.

## Consequences

Khách có thể bắt đầu ngay. API 429 thông báo khi vượt quota, kèm Retry-After nếu có thời
điểm thử lại. Dữ liệu phiên và hành động thanh toán mô phỏng giữ ranh giới hiện có.

Regression test chạy production configuration với storage fixture, xác nhận tạo phiên
hai chế độ và dùng chung visitor limit theo cả hai thứ tự. Ownerless reads trả 404.
Validation không gọi model thật.

[API contract](../api/API_CONTRACT.md) · [Sandbox architecture](../architecture/SANDBOX_ARCHITECTURE.md)
