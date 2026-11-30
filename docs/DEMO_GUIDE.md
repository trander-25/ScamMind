# Hướng dẫn trải nghiệm ScamMind

Mở app native bằng `./scripts/start_product.ps1`, sau đó vào [ScamMind](http://127.0.0.1:8080). Các giao dịch trong điện thoại là thao tác mô phỏng. Khi nhấn kiểm tra hoặc gửi câu trả lời, ứng dụng gọi API và DeepSeek theo cấu hình máy chủ.

## Bốn tab

| Tab | Vai trò |
| --- | --- |
| Trang chủ | Bài toán, ba mức ngữ cảnh và hai cách trải nghiệm; background hình ảnh riêng. |
| Trợ lý AI | Kể tình huống hoặc dán hội thoại, xem đánh giá và mở lại lịch sử chat. |
| Mô phỏng giao dịch | Chọn kịch bản trong một danh sách, đọc tình huống, thao tác trong ví và trả lời ScamMind. |
| Tích hợp / Developers | Hướng dẫn nối ngân hàng/ví với API, streaming, quyết định và khôi phục request. |

## Bắt đầu với Cold-start

1. Mở **Mô phỏng giao dịch** và chọn **Kẻ lừa đảo chưa được biết đến**. Đọc vai diễn ở cột kịch bản.
2. Trong điện thoại chọn **Chuyển tiền**, người nhận mẫu, rồi **Tiếp tục**. Ban đầu để trống nội dung chuyển tiền để hệ thống chỉ biết dữ liệu thanh toán.
3. Chọn **Xác nhận & kiểm tra**. Lượt này chỉ gửi giao dịch và yêu cầu kiểm tra chung. Câu chuyện tuyển dụng chưa được gửi.
4. Đọc câu hỏi thực từ API. Nếu có câu hỏi phù hợp, dùng gợi ý nhập vai bên ngoài điện thoại để điền câu trả lời, rồi nhấn **Gửi câu trả lời**. Bạn có thể tự thay nội dung.
5. Chọn chia sẻ hội thoại. **Điền bằng chứng mẫu** chỉ điền ô nhập. **Chia sẻ & phân tích lại** mới gửi đoạn đó lên máy chủ.
6. Xem **Đánh giá** bên cạnh phone hoặc phía dưới trên mobile khi đã có kết quả.
7. Chọn **Xem khuyến nghị & quyết định**, rồi tạm hoãn, hủy hoặc tiếp tục mô phỏng theo lựa chọn mà policy ví demo cho phép.

Kết quả, câu hỏi và số lượt có thể khác nhau theo model. Assessment hiển thị dữ liệu thực nhận được.

## Các kịch bản khác

- **Partial Context** có một đoạn tin nhắn ngắn. Cho phép sử dụng đoạn đó ở màn xác nhận để thử cách hệ thống hỏi phần còn thiếu.
- **Full Context** có đầy đủ hoàn cảnh mẫu. Đọc trước và chọn cho phép sử dụng hội thoại; assessment chỉ hiển thị phần máy chủ cấp quyền.
- **Giao dịch bất thường** dùng trigger risk-triggered và mandatory warning của ví demo. Quy tắc mô phỏng giữ tạm hoãn khi action là PAUSE_AND_VERIFY.
- **Giao dịch hợp lệ** chứa thông tin hàng đã nhận và đối chiếu hóa đơn. Theo dõi cách hệ thống xem xét giải thích hợp lý.
- **Người dùng không muốn chia sẻ** có nút từ chối và kết thúc. Backend xử lý decline để tôn trọng lựa chọn.
- **Tùy chỉnh** cho nhập số tiền và nội dung trong điện thoại, bổ sung hội thoại khi chia sẻ. Các cờ khác dùng mặc định fixture; không còn dialog Cấu hình.

**Làm lại** hoặc đổi kịch bản trong danh sách bắt đầu một lượt mô phỏng mới. Phiên cũ vẫn nằm trong lịch sử. Đổi tab và refresh chỉ đọc lại state, còn yêu cầu phân tích phát sinh từ thao tác gửi có chủ đích. Phiên có lượt đang xử lý tự kiểm tra trạng thái khi mở lại; sau lỗi mạng có thể chọn **Kiểm tra lượt trước**.

Trợ lý AI hiển thị tin nhắn, mục lịch sử tạm và trạng thái xử lý ngay khi gửi. Máy chủ chạy task
AI sau các kiểm tra quyền/ngân sách và lưu kết quả cuối ở nền. Không cần nhập giao dịch ở form
riêng. Nếu chưa đồng bộ được database, UI hiện thông báo để người dùng giữ nội dung.

## Truy cập và giới hạn

Khách truy cập có thể thử Sandbox ngay. Trợ lý AI và Sandbox dùng chung giới hạn theo hồ sơ trình duyệt, IP và ngân sách AI toàn máy chủ. Mỗi phiên có owner token riêng. Khi vượt giới hạn, giao diện thông báo và hiển thị thời gian chờ nếu API cung cấp.

Hồ sơ trình duyệt giữ quyền mở lại phiên trong localStorage. Transcript và evidence ở máy chủ. Người dùng chung hồ sơ trình duyệt có thể mở lịch sử. Chọn **Xóa phiên** để xóa trên máy chủ. Retention mặc định 7 ngày.

OCR ảnh đang deferred. Bằng chứng nhận dạng text được hỗ trợ. Độ trễ model cần thời gian trả lời thực. AI có thể mắc lỗi, đánh giá cần được xem cùng bằng chứng và hướng dẫn xác minh. Hiệu quả nghiên cứu và mức giảm tổn thất cần đánh giá riêng.

## Profile tương tác mới

Một request DeepSeek sinh phản hồi và structured intelligence. UI nhận từng câu đã kiểm tra qua
SSE, rồi cập nhật assessment khi result cuối hợp lệ. Bằng chứng text tối đa 64.000 ký tự/field,
application prompt cap 256KiB và body cap 512KiB. Memory rate limits 60 mutations/phút theo
visitor/session và 600/IP/phút dùng chung hai bề mặt. Money/concurrency vẫn ở SQL. Xem
[review live nhỏ](validation/LATENCY_AND_CONTEXT_REVIEW.md); chưa có public scale hoặc quality SLO.

## Develop VPS profile

Nút Ghi lại sự việc đã bỏ; dùng lịch sử chat. Sau đánh giá, user vẫn hỏi tiếp được trong cùng
session và bấm câu hỏi gợi ý do model tạo theo nội dung vừa trao đổi. Message có paragraph/bullet
và emphasis nhẹ, font Việt/Anh có weights400/600/700. Legacy report links còn đọc được dữ liệu cũ.
Khi server busy, giữ nội dung để user gửi lại sau; không tự thêm paid inference. Native profile
2 vCPU/3GB và actual checks ở [VPS review](validation/VPS_DEMO_REVIEW.md).

Giao diện mới giữ navbar cố định, hero theo viewport và scroll reveal một lần. History có khung;
không còn mục Lịch sử và dữ liệu hoặc Nhật ký kỹ thuật. [Phạm vi visual](validation/UX_REFINEMENT.md).

Phone demo vừa chiều cao còn lại dưới toolbar ở màn hình hiện tại, cuộn nội dung trong phone.
Mobile đặt tình huống/assessment sau phone. Trang chủ không còn phần liệt kê paper hoặc nút
Tắt hiệu ứng; hiệu ứng tự hoạt động theo visibility và giảm motion hệ điều hành.
