Chọn một trong sáu tình huống chính hoặc bấm **Xem thêm tình huống**. Trên mobile, mở
**Tình huống** ở thanh trên cùng rồi bấm **Vào ví demo** sau khi chọn. Giải thích và trạng thái ví
nằm dưới lưới. Mỗi tình huống có sẵn người nhận.
Nhập hoặc giữ số tiền mẫu, bấm **Xem lại giao dịch**, rồi xác nhận hoặc xem lưu ý của ví.
Các màn kết quả ghi số tiền, người nhận và trạng thái. Tình huống đỏ hiển thị giao dịch bị chặn
và cho phép nhờ ScamMind giải thích.

# Demo public hiện tại

Mở https://scammind.pacevant.live. Đã xác minh real API/SQL/DeepSeek/SSE, Enter/history/delete
và normal no-inference Simulator bằng bounded deployment smoke. [Actual report](validation/VPS_DEPLOYMENT_2026-11-30.md).
Native đã chạy trên main; không tự cập nhật VPS khi chỉ push code. Các giới hạn static-only
bên dưới là phạm vi đợt refactor trước deployment, được supersede bởi report mới cho các cases đã chạy.


# Hướng dẫn demo ScamMind

Source mới trên develop: Personal gửi trực tiếp, Simulator bỏ màn hình consent; client vẫn
gửi technical consent=true, report sharing=false. Chat/Simulator fit visual viewport và cuộn
trong panel; mobile nút Tình huống mở role/assessment. Tích hợp ưu tiên mô hình B2B2C, quyền
sở hữu và các bước kết nối; API reference nằm trong details. Chưa push/deploy revision UI này;
live vẫn 7eaa876. [Review và kích thước kiểm tra](validation/MOBILE_DEMO_REFINEMENT.md).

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
| Kiểm tra an toàn | User chủ động mô tả/paste text rồi gửi ngay, cùng Core, history browser profile và assessment mở khi cần |
| Mô phỏng giao dịch | Phone client + Mock Partner synthetic context; cùng Core/REST, không payment system thật |
| Tích hợp | Thay adapter bằng partner backend, contracts/auth/SSE/advisory output, partner giữ payment |

VI/EN ở navbar. Font và artwork riêng ScamMind; ảnh MoMo chỉ tham khảo layout, không copy PII/assets.

## Chọn kịch bản

| ID | Cách trải nghiệm | Điều cần quan sát khi runtime được phép kiểm |
| --- | --- | --- |
| legitimate | Xanh · Trả tiền cho người quen → Xác nhận | Ví mô phỏng ghi nhận chuyển tiền. Không mở phiên AI. |
| routine_screen | Xanh · Trả tiền ăn → Xác nhận → Chi tiêu hằng ngày | Hỏi một câu, hoàn tất qua Mock Partner. Không mở phiên AI. |
| cold | Xanh · Đóng phí nhận việc → tự mô tả điều người tuyển dụng yêu cầu | ScamMind dùng nội dung người xem gửi để chọn câu hỏi hoặc hướng dẫn. |
| risk | Xanh · Giao dịch bất thường → Xem bước bảo vệ | Ví yêu cầu rà soát dù nhãn xanh. Sau kết quả cho phép, xác nhận lần cuối. |
| yellow | Vàng · Người nhận có nhãn vàng | Nhấn nhãn để xem ý nghĩa. Chọn xác nhận hoặc chủ động kiểm tra với ScamMind. |
| held | Đỏ · Ví tạm giữ để kiểm tra | Dừng, nhờ ScamMind, hoặc vào bước rà soát của ví. Chỉ xác nhận sau khi ví cho phép. |
| blocked | Đỏ · Ví đã chặn giao dịch | Có thể dừng hoặc hỏi ScamMind. Không có lựa chọn thanh toán. |
| partial / full | Vàng · Chọn gửi tin nhắn mẫu rồi bấm Kiểm tra với ScamMind | Lượng context phụ thuộc phần chia sẻ và các lượt người dùng gửi. |
| insufficient | Vàng · Giữ riêng lý do → Không chia sẻ thêm | Người dùng kết thúc việc cung cấp thêm ngữ cảnh. |
| custom | Tự chọn · Nhập ngữ cảnh của bạn | Receiver Risk và Transaction Risk chưa có dữ liệu. |
| failed | Xanh · Ví xử lý thất bại | Ví mô phỏng trả biên nhận thất bại dù đã cho phép gửi. |

**Đổi** mở danh sách người nhận mẫu theo Ví hoặc Ngân hàng. Tìm bằng tên hoặc phần mã hiển thị.
Ở bước hỏi nhanh có sáu mục đích, ô tự viết và tùy chọn bỏ qua. Với câu hỏi từ ScamMind, chọn một
trong tối đa ba câu gợi ý hoặc tự nhập, rồi bấm gửi. Chỉ chọn gửi hội thoại nếu muốn model đọc
tin nhắn mẫu. Hành động mở hỗ trợ gửi consent flag, với `partner_consent=false`.

Nếu phiên chưa hoàn tất, người dùng có thể bổ sung ngữ cảnh. Nếu hỗ trợ tự nguyện gặp lỗi, nút kết thúc
hỗ trợ xuất hiện khi ví cho phép. Hold vẫn cần rà soát, hard block vẫn chặn. Outcome thành công là
trạng thái của ví mô phỏng. [Luồng nghiệp vụ và kiểm chứng](validation/TRANSACTION_FLOW_AUDIT.md)

## Đối tác thật

Backend đối tác gọi /v1/partner/entry và chỉ tạo /v1/partner/sessions khi cần, có user consent.
Key X-Partner-Key backend-only; endpoints trả503 khi PARTNER_API_KEY chưa cấu hình. Không đặt key
ở browser. Sau đó cùng messages/revision/request_id/SSE contracts. Core giữ reusable; đối tác sở hữu
payment authorization/execution. Shared-key boundary chưa thay tenant/delegated auth production.

## Lịch sử và lỗi

**Lịch sử giao dịch** trong ví hiển thị tình huống, trạng thái, số tiền và thời gian. Hộp lịch sử
chat ở **Kiểm tra an toàn** chỉ liệt kê phiên chat. Biên nhận giao dịch thường lưu trên trình duyệt.
Phiên có AI giữ ID và owner token trong lịch sử của ví, còn hội thoại đọc qua API và có retention
mặc định bảy ngày. Cùng một browser profile có thể đọc lịch sử đã lưu. Có thể mở mục rồi dùng
**Xóa phiên**. Mất stream có thể kiểm tra lượt trước mà không tạo inference mới.

## Phạm vi kiểm chứng

Đã build, kiểm mã và xem Chrome preview trên desktop, tablet và mobile. Preview dùng Mock Partner
Adapter cô lập và phản hồi mẫu cho AI. Kiểm chứng qua FastAPI, SQL và DeepSeek thật được để lại cho
đợt chạy runtime. [Review và acceptance checklist](validation/TRANSACTION_FLOW_AUDIT.md)
