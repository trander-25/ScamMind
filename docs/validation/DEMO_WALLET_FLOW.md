# Rà soát giao diện Ví demo

Các ảnh tham chiếu giúp xác định trình tự chọn người nhận, nhập tiền, xem biên nhận và cảnh báo
trước khi chuyển. Giao diện dùng nhận diện ScamMind, bố cục và nội dung riêng, các tên và mã ví
mẫu từ server. Màu xanh, vàng và đỏ lấy cảm hứng từ [tài liệu bảo mật MoMo](https://www.momo.vn/blog/momo-co-an-toan-khong-giai-dap-tu-a-z-thong-tin-c198dt2342).

| Trạng thái Mock Partner | Hiển thị trong ví | Hành vi server |
| --- | --- | --- |
| allowed | Xanh, Ví chưa cảnh báo | Luồng thông thường hoặc câu hỏi nhanh tùy tình huống |
| warning | Vàng, Ví lưu ý kiểm tra | Tình huống mẫu yêu cầu kiểm chứng với ngân hàng hoặc ví |
| blocked | Đỏ, Ví đã chặn giao dịch | Giao dịch bị chặn, người dùng vẫn có thể yêu cầu ScamMind hỗ trợ |

Tín hiệu ví dựa trên payment_status và dùng nhãn chữ cùng màu. Đánh giá của ScamMind dựa
trên nội dung người dùng chọn chia sẻ và dữ liệu đã được cung cấp qua Integration API.
Lưới hai cột và ô giải thích bên dưới dùng chung trên desktop và dialog mobile. App giữ
các nút chính trong dock ở đáy khung, vùng nội dung cuộn riêng.

Câu hỏi mục đích có ba lựa chọn, ô tự viết và nút bỏ qua khi quy tắc entry cho phép. Bản
nháp bị bỏ qua được xóa. Câu hỏi từ ScamMind lấy tối đa ba quick_replies từ phản hồi thực
tế của API. Chạm vào gợi ý sẽ điền ô để người dùng sửa hoặc gửi. Khi API chỉ trả câu hỏi,
người dùng vẫn có thể tự viết. Quy tắc chặn và xác minh do Mock Partner thực thi.

Build frontend, scoped ESLint và git diff --check đều đạt. Chrome kiểm ở 1440×900, 820×1180,
390×844, 320×568 và 844×390. Không có tràn ngang hoặc lỗi JavaScript trong các luồng đã
chạy. Desktop và mobile đã xem ảnh biên nhận, bộ chọn, cảnh báo vàng, đỏ và câu hỏi.

Trên localhost, API demo thật đã xác nhận luồng xanh hoàn thành, câu hỏi nhanh có thể bỏ
qua mà không gửi bản nháp, vàng cần xác minh và đỏ giữ chặn. Nhánh hỏi đáp được kiểm qua
hai lượt phản hồi fixture trong trình duyệt, gồm giới hạn ba gợi ý, sửa câu trả lời rồi gửi
và giữ kiểm soát của ví. Lượt rà soát dùng API local cho chính sách demo và dùng fixture cho
phản hồi AI, vì vậy chưa đánh giá chất lượng gợi ý từ mô hình. Ảnh và kết quả chi tiết nằm
trong local/mobile-demo/, thư mục ignored. Web local tại cổng 8080 đã phục vụ build mới.


## Mobile và màn kết quả

Luồng mới bắt đầu ở màn chuyển tiền với người nhận của tình huống đã chọn. Người dùng xem
lại số tiền và người nhận trước khi xác nhận. Nếu ví hỏi mục đích, lựa chọn thường ngày hoặc
**Bỏ qua và tiếp tục** đi thẳng đến biên nhận khi API xác nhận. Ô tự viết mở theo yêu cầu.
Khi AI có câu trả lời gợi ý, chạm lựa chọn rồi gửi. Các bước kiểm chứng, thêm hội thoại và
từ chối chia sẻ vẫn truy cập được từ màn hỗ trợ.

Trên mobile, Tình huống nằm cùng hàng với tiêu đề ví, Làm lại nằm trong dialog. Hai nút ngắn
trong thanh đáy xếp ngang. Màn ngang dùng hai cột cho form và chi tiết biên nhận. Màn kết quả
thành công, dừng, hoãn và yêu cầu xác minh hiển thị theo payment-outcome. Trạng thái đỏ hiển
thị biên nhận bị chặn từ kết quả entry và nút nhờ ScamMind giải thích.

Kiểm tra lại Chrome ở 1440×900, 820×1180, 390×844, 320×568 và 844×390. Màn số tiền và xem lại
vừa vùng cuộn ở cả năm kích thước với tình huống người quen và ghi chú trống. Không có lỗi
JavaScript hoặc tràn ngang. API demo local trả biên nhận thành công cho luồng thông thường
và màn dừng cho lựa chọn dừng. Các kiểm soát đỏ/vàng vẫn được xác nhận qua API, gồm trả
partner_blocked và partner_verification_required. Nhánh trả lời ngắn và tự viết dùng hai lượt
fixture trong browser. Build và ESLint phạm vi Simulator đều đạt. Chưa kiểm trên thiết bị thật.

## Màn hướng dẫn sau khi ví chặn

Danh sách từ ScamMind nằm trong khối **Cách kiểm chứng**. Câu liên hệ ví mặc định chỉ xuất
hiện khi giao dịch cần xác minh và API không có nội dung hướng dẫn. Khi ví đã chặn, thanh
đáy có **Hỏi thêm** nếu phiên còn mở và **Về ví**, vì giao dịch đã dừng theo chính sách ví.
Các câu hỏi gợi ý nằm trong phần mở rộng. Ở trạng thái khác, nút dừng và hỏi thêm dùng viền
và khoảng cách rõ.

Build, ESLint và git diff --check đạt. Đã kiểm giao diện chặn ở chiều rộng 320, 390 và 1440 px
với API entry local và phản hồi AI dạng fixture. Xác nhận hai nút trong viewport, **Hỏi thêm**
mở và đặt focus vào ô trả lời, **Về ví** về bước nhập tiền cùng tình huống đã chặn.

## Rút gọn màn ví trên mobile

Ẩn thanh cuộn của vùng ví và bộ chọn, vẫn cuộn được nội dung dài. Màn hướng dẫn trong ví hiện tối đa hai bước, đánh giá đầy đủ vẫn ở khu vực tình huống. Nội dung hội thoại mẫu và nút phụ hiển thị trực tiếp. Kiểm bố cục và nút ở 320, 390 và 1440 px với phản hồi AI fixture qua trình duyệt.

Màn hỏi mục đích hiện ô nhập cùng ba lựa chọn. Placeholder có ví dụ ngắn bằng tiếng Việt và tiếng Anh. Bấm lựa chọn nhanh hoặc bỏ qua sẽ xóa bản nháp chưa gửi.

### Hỏi đáp ngay dưới biên nhận

Trong tình huống đóng phí nhận việc, ví giữ biên nhận khi đặt câu hỏi hoặc chạy ScamMind.
Sau khi câu hỏi hiện, khung ví tự cuộn tới phần mới và đưa focus vào đó. Chế độ giảm chuyển
động dùng cuộn tức thời. Nút quay lại góc trái đưa người dùng về bước trước hoặc về màn
chuyển tiền từ biên nhận kết quả.

Màn xác nhận hiển thị nhịp xử lý tối thiểu 900 ms nếu API trả nhanh. Request bắt đầu ngay.
Nếu luồng chuyển tiếp sang kết quả, mốc thời gian dùng chung với yêu cầu entry. Khi API trả
lỗi, ví hiển thị lỗi ngay. Kết quả thanh toán lấy từ phản hồi của Mock Partner.

Build, ESLint và kiểm tra Chrome tại 320×568, 390×844 và 1440×900 đã đạt. Kiểm API local
cho câu hỏi nhanh và giao dịch hoàn tất, focus tự động, giảm chuyển động và quay lại.
