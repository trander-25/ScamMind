# Demo public hiện tại

Mở https://scammind.pacevant.live. Đã xác minh real API/SQL/DeepSeek/SSE, Enter/history/delete
và normal no-inference Simulator bằng bounded deployment smoke. [Actual report](validation/VPS_DEPLOYMENT_2026-11-30.md).
Native đã chạy trên main; không tự cập nhật VPS khi chỉ push code. Các giới hạn static-only
bên dưới là phạm vi đợt refactor trước deployment, được supersede bởi report mới cho các cases đã chạy.


# Hướng dẫn demo ScamMind

2026-11-30. Source refocus B2B2C; API/SQL/AI của revision này chưa được chạy xác minh.
Không dùng screenshot/preview để tuyên bố engine hoặc database đã hoạt động.

## Chạy native

```powershell
uv sync --locked --extra product
$env:PYTHONPATH='.'
./scripts/start_product.ps1
```

Web: http://127.0.0.1:8080 ; API docs: http://127.0.0.1:8080/docs.
Không Docker. Launcher build nếu esbuild tools đã cài; build riêng: `node scripts/build_frontend.cjs`.
Giữ `.env` hiện hữu; không in/copy secrets. SQL connectivity và key/provider phải hợp lệ.
Startup trước đó từng timeout SQL; chưa xác minh được sửa trong lượt này. Không reset DB/ledger.
Một worker theo ADR-0014. VPS VN/SG và DB US East có độ trễ liên vùng, chưa có deployment/SLO.

## Bốn tab

| Tab | Trải nghiệm |
| --- | --- |
| Trang chủ | USP phòng vệ nhận thức, vấn đề manipulation ngoài app, trách nhiệm đối tác/Core, context và loop5 bước |
| Kiểm tra an toàn | User chủ động mô tả/paste text, explicit consent, cùng Core, history browser profile và assessment mở khi cần |
| Mô phỏng giao dịch | Phone client + Mock Partner synthetic context; cùng Core/REST, không payment system thật |
| Tích hợp | Thay adapter bằng partner backend, contracts/auth/SSE/advisory output, partner giữ payment |

VI/EN ở navbar. Font và artwork riêng ScamMind; ảnh MoMo chỉ tham khảo layout, không copy PII/assets.

## Chọn kịch bản

| ID | Cách trải nghiệm | Điều cần quan sát khi runtime được phép kiểm |
| --- | --- | --- |
| legitimate | Người quen, trả tiền ăn, xác nhận | NOT_REQUIRED, zero LLM/session; outcome mock từ server |
| routine_screen | Confirm rồi chọn Sinh hoạt | QUICK_SCREEN -> SCREEN_COMPLETE, zero LLM, không kết luận an toàn |
| cold | Người nhận mới, không warning; chọn Công việc và tự kể phí nhận việc | Zero-LLM screen trước; consent rồi adaptive question/grounded guidance |
| blocked | Confirm | Partner block hiển thị; xin AI giải thích vẫn không có bypass |
| risk | Confirm | Partner warning/control; AI không tự gán high chỉ vì partner warning |
| partial | Đọc sample, tự chọn share và Ask ScamMind | Không đoán phần chưa chia sẻ, chỉ hỏi material gap |
| full | Xem purpose và chọn share sample | Giải thích cues ngay, không hỏi lại facts đã có |
| insufficient | Ask rồi từ chối chia sẻ thêm | Tôn trọng decline/uncertainty, giữ partner controls |
| custom | Tự nhập purpose/context | Không hidden truth hoặc verdict mẫu |

Role/sample answers chỉ giúp nhập vai; bấm sample chỉ điền ô. Conversation checkbox là lựa chọn
chia sẻ thật trước AI call. Không chọn share thì model không nhận hội thoại mẫu. Consent AI
processing/storage và optional contextual report sharing riêng. Bình thường không phải làm AI check.

Sau final guidance có pause/cancel/return (theo partner control); có thể hỏi tiếp/cung cấp thông tin
mới nếu phiên còn active. PAUSE_AND_VERIFY khiến Mock Partner tạm hoãn theo demo policy; partner
hard block/mandatory không có bypass. Outcome không chứng minh ngăn fraud hoặc thu hồi tiền.

## Đối tác thật

Backend đối tác gọi /v1/partner/entry và chỉ tạo /v1/partner/sessions khi cần, có user consent.
Key X-Partner-Key backend-only; endpoints trả503 khi PARTNER_API_KEY chưa cấu hình. Không đặt key
ở browser. Sau đó cùng messages/revision/request_id/SSE contracts. Core giữ reusable; đối tác sở hữu
payment authorization/execution. Shared-key boundary chưa thay tenant/delegated auth production.

## Lịch sử và lỗi

LocalStorage giữ session ID/token, receipt/metadata; không nhận dạng một người trên nhiều máy.
Ai dùng chung browser profile có thể đọc; transcript từ API owner-scoped, retention mặc định7 ngày,
xóa qua UI/API. Pending write khác saved. Mất stream: kiểm status cũ, không tự mở inference mới.
Lỗi giữ nội dung, không giả lập phân tích thành công. Entry/normal không tạo history AI.

## Phạm vi kiểm chứng

Đã build, source lint/type checking, xem screenshots desktop/tablet/mobile. Preview có entry layout
fixtures, không provider output. Chưa chạy test suite, native backend/SQL/DeepSeek, functional acceptance,
benchmark hoặc human study. [Review và acceptance checklist](validation/COGNITIVE_DEFENSE_REVIEW.md).
