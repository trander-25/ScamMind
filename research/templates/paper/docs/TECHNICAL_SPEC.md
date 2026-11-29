# Technical specification — chưa phân tích

## TECHNICAL_SPEC

Liệt kê requirement IDs từ traceability. Mỗi requirement phải có provenance và source locator;
không có method mặc định trong template. Ghi invariants, error conditions và các chi tiết còn thiếu.

## ARCHITECTURE

Sau khi đọc nguồn, vẽ component/data-flow Mermaid, phân biệt graph paper công bố với thiết kế
implementation. Đánh dấu rõ adapter trung lập, orchestration và phần extension.

## COMPONENTS

| Component | Trách nhiệm | Input / Output | Requirement IDs | Implementation | Status |
| --- | --- | --- | --- | --- | --- |

Chưa có component đã xác nhận hoặc implement. Không điền các tên agent do dự án tự nghĩ ra
rồi xem như architecture paper.

## DATA_SCHEMA

Mô tả field/type/constraints/source cho schema của paper. Chỉ tái sử dụng shared contract khi
semantics phù hợp; giữ schema đặc thù trong package. Chưa có taxonomy hoặc cognitive schema.

## Implementation assumptions và deviations

Mỗi thay thế/giả định liên kết requirement ID, rationale, effect on fidelity và cách kiểm chứng.
Tách INFERRED/EXTENSION khỏi EXPLICIT; chi tiết UNDISCLOSED không được tự điền vào baseline.
