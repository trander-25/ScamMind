# Promotion gate — research thành reusable capability

Gate này là quyết định kiến trúc có evidence, không phải runtime framework đã implement.
Hiện không có capability hoặc paper nào accepted cho ScamMind product.

Một đề xuất chỉ sẵn sàng review khi có:

1. Nguồn/version, traceability, implementation scope, assumptions và deviations đã ghi rõ.
2. Use case/caller thực tế, trách nhiệm capability, public contract và owner.
3. Evaluation so với baseline tương thích, run/config/dataset references và giới hạn transfer.
4. Phân tích failure modes, missing context, latency/cost budget nếu liên quan và dữ liệu cần dùng.
5. ADR nêu alternatives, acceptance criteria, compatibility/migration và rollback/removal path.
6. Kế hoạch tách khỏi research internals; dependency graph tuân thủ architecture rules.

ADR accepted cho phép implementation theo scope đã quyết định; không tự hợp thức hóa mọi
biến thể paper hoặc mọi context mode. Sau thay đổi, cập nhật registry integration status,
capability/module/pipeline docs và kiểm tra behavior cần giữ. Bản reproduction vẫn truy vết được
và không bị sửa âm thầm để khớp sản phẩm. Nếu evidence thiếu, giữ candidate/not_assessed và nêu
việc còn thiếu; không tạo product adapter giả để đánh dấu tiến độ.
