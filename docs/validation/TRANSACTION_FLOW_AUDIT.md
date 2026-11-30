# Audit luồng giao dịch mô phỏng

## Phát hiện và thay đổi

| Trước khi sửa | Luồng hiện tại |
| --- | --- |
| Màu xanh, vàng, đỏ lấy trực tiếp từ quyền thanh toán. | Tách Receiver Risk, Transaction Risk và Partner Payment Status. Nhãn xanh vẫn có thể đi vào rà soát giao dịch. |
| Bộ chọn chỉ nạp tình huống. Thiếu danh sách người nhận và màn giải thích nhãn. | Giữ điểm vào nhanh. Thêm chọn Ví hoặc Ngân hàng, tìm tên/mã mẫu và bottom sheet cho nhãn. Mở sheet và đổi tình huống không tạo lượt AI. |
| Signed receipt tái dùng được nhưng chưa có attempt state để chốt một lần. | Attempt gắn fixture, số tiền, phiên AI và outcome. Lặp cùng action trả cùng biên nhận. Đổi người nhận hoặc số tiền cần attempt mới. |
| Chưa biểu diễn riêng tạm giữ và chặn. | Review hoặc tạm giữ chỉ trở về xác nhận sau quyết định của ví. Chặn hẳn chỉ có lựa chọn dừng hoặc hỗ trợ nhận thức. |
| Kiểm tra số tiền chưa thống nhất với nguồn tiền mẫu và chưa có kết quả thực thi thất bại. | Kiểm số VND nguyên dương và tổng tiền cộng phí ở server. Có màn thành công, thất bại, tạm hoãn và dừng. |
| Bảng giám khảo chỉ có một nhãn ví. | Hiển thị vai trong tình huống, ba trục trạng thái, đóng góp của ScamMind và kết quả từ ví. |

## Tham chiếu

- Hướng dẫn chính thức về nhãn người nhận mô tả ba nhóm tín hiệu. Thông tin nhãn vàng yêu cầu người dùng kiểm tra kỹ. ScamMind Demo giữ quyền thanh toán ở trường riêng. [Nhãn người nhận](https://www.momo.vn/blog/nhan-nguoi-nhan-c198dt2858)
- Hai điểm dừng được MoMo công bố giúp phân biệt tín hiệu người nhận với cảnh báo phát sinh khi giao dịch có dấu hiệu bất thường. [Hai điểm dừng an toàn](https://www.momo.vn/tin-tuc/thong-cao-bao-chi/momo-cung-chinh-phu-xay-dung-phan-xa-kiem-truoc-8964) · [Tính năng bảo mật của MoMo](https://www.momo.vn/blog/momo-co-an-toan-khong-giai-dap-tu-a-z-thong-tin-c198dt2342)
- Ảnh người dùng cung cấp được đối chiếu theo thứ tự chọn người nhận, nhập số tiền, xem chi tiết, xác nhận và cảnh báo. Giao diện dùng màu hồng của ScamMind, tên/mã mẫu, ô nhập, bottom sheet và nút đáy. Quy trình rà soát và kết quả được cấp lại quyền là thiết kế mô phỏng của dự án. [Chuyển tới ví](https://www.momo.vn/huong-dan/huong-dan-chuyen-tien-bang-vi-momo) · [Chuyển tới ngân hàng](https://www.momo.vn/huong-dan/huong-dan-chuyen-tien-den-ngan-hang-noi-dia-bang-vi-momo)

## Ma trận luồng

| Hành động | Kết quả mong đợi | Kiểm chứng |
| --- | --- | --- |
| Xanh, giao dịch thường | Xác nhận và hoàn tất nếu Mock Partner ghi kết quả thành công. | Chrome preview, không có request tạo phiên AI. |
| Xanh, hỏi nhanh rồi chọn lựa chọn sinh hoạt | Kết thúc hỏi nhanh và chuyển sang kết quả của ví. | Chrome preview, không có request tạo phiên AI. |
| Xanh, mô tả phí nhận việc | Mở phiên hỗ trợ và gửi văn bản đã nhập. Tối đa ba gợi ý với ô viết ngay bên dưới. | Chrome preview, phản hồi AI dạng fixture. |
| Xanh, giao dịch bất thường | Rà soát bởi ví, nhận quyền rồi xác nhận lại. | Chrome preview. |
| Vàng, mở chi tiết rồi xác nhận | Nhãn vàng là tín hiệu độc lập. Nếu ví cho phép, xác nhận không cần AI. | Chrome preview. |
| Vàng, yêu cầu hỗ trợ | Câu hỏi hoặc hướng dẫn từ API. Người dùng quyết định chia sẻ và có thể kết thúc hỗ trợ tự nguyện khi được phép. | Chrome preview, phản hồi AI dạng fixture. |
| Đỏ, tạm giữ và hoàn tất hỏi đáp | Hold tiếp tục cho đến khi Mock Partner rà soát. Tải lại đọc trạng thái hiện hành và không tạo lượt AI. | Chrome preview và kiểm guard qua adapter cô lập. |
| Đỏ, được ví cấp phép sau rà soát | Quay về xác nhận lần cuối. | Chrome preview. |
| Đỏ, chặn hẳn | Dừng hoặc nhận trợ giúp. Không có bước xác nhận lại. | Chrome preview và kiểm guard qua adapter cô lập. |
| Từ chối thêm ngữ cảnh | Kết thúc bước hỏi thêm. | Chrome preview, phản hồi AI dạng fixture. |
| AI timeout | Báo lỗi. Có thể kết thúc hỗ trợ tự nguyện khi ví cho phép. Hold vẫn cần rà soát. | Chrome preview với timeout fixture. |
| Đổi người nhận, số tiền, gửi lặp, số tiền sai | Kiểm lại attempt, dùng outcome cũ cho action lặp và từ chối số tiền sai. | Chrome preview và kiểm guard qua adapter cô lập. |
| Ví trả lỗi thực thi | Hiển thị thất bại. | Chrome preview với fixture `failed`. |

## Kiểm chứng và giới hạn

- Build bằng `node scripts/build_frontend.cjs`, kiểm cú pháp JavaScript, ESLint cho các file frontend liên quan, Ruff và mypy cho `apps/api/main.py` và `apps/api/mock_partner.py`, cùng diff check. Các kiểm tra đều đạt.
- Chrome qua Playwright trên bản build tại 1440×900, 820×900, 390×844, 320×568 và 740×390. Kiểm responsive width, nút đáy, đóng nhãn bằng Escape, tra cứu người nhận và giao diện tiếng Anh tại 320 px. Không ghi nhận lỗi JavaScript trên các luồng đã kiểm. Bản preview gọi Mock Partner Adapter trong một tiến trình cô lập và dùng phản hồi mẫu cho hội thoại. Luồng hoạt động thật tiếp tục sử dụng session API, Core, JointTurn, DeepSeek và persistence sẵn có.
- Rà soát của ví là thao tác synthetic trên fixture. Phí, số dư, tín hiệu và biên nhận đều là dữ liệu mô phỏng. Chọn bắt đầu lại sau cập nhật server vì attempt cũ không dùng được với token v2. Attempt hiện tại có phạm vi một process và một giờ.
- Chưa xác minh full end-to-end qua FastAPI, SQL và DeepSeek thật trong đợt này. Chưa chạy suite, benchmark, reset dữ liệu hoặc deploy. Không đánh giá hiệu quả phát hiện lừa đảo từ fixture giao diện.

[Kiến trúc và state machine](../architecture/SANDBOX_ARCHITECTURE.md) · [API contract](../api/API_CONTRACT.md) · [Hướng dẫn demo](../DEMO_GUIDE.md)
