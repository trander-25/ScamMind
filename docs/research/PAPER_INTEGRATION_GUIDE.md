# Paper integration guide

Research implementation giữ nhiệm vụ tái hiện nguồn gốc; sản phẩm cần hợp đồng hành vi ổn định
và giới hạn vận hành riêng. Vì vậy không import trực tiếp `research/papers` từ product pipeline.
Một phương pháp paper có tiềm năng không đồng nghĩa phù hợp cho mọi context mode của ScamMind.

1. Hoàn thiện technical spec, traceability, assumptions và reproduction status.
2. Xác định capability cụ thể có use case tái sử dụng; chỉ ra input/output, invariants, failure
   modes và mức phụ thuộc vendor/data. Không promotion nguyên paper chỉ bằng cách rename.
3. Đánh giá cùng baseline/task/split/budget thích hợp; ghi evidence và giới hạn chuyển miền.
4. Viết ADR với rationale, alternatives, ownership, version/compatibility, privacy implications,
   acceptance criteria và rollback/removal path. Reference run reports; không chỉ ghi cảm nhận.
5. Sau khi ADR accepted, tạo implementation trung lập trong capabilities, adapter và tests.
   Giữ bản reproduction để traceability; shared package không import ngược research.
6. Product pipeline inject capability qua public interface, dùng config explicit; cập nhật
   registry integration status, architecture/module docs và roadmap trong cùng thay đổi.

Gate chi tiết tại [PROMOTION_GATE](../integration/PROMOTION_GATE.md). Không có method nào được
chấp nhận vào product trong Phase 0; không có model/risk schema, capability hoặc product pipeline
được tạo để ngầm mặc định kết quả gate. Full/Partial/No Context cần được kiểm chứng riêng.
