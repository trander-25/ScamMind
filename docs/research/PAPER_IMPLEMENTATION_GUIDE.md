# Paper implementation guide và research fidelity

## Nguồn yêu cầu

| Provenance | Ý nghĩa | Cách xử lý |
| --- | --- | --- |
| EXPLICIT | Paper công bố trực tiếp | Ghi version, section và page/figure/table cụ thể |
| INFERRED | Suy luận hợp lý từ nội dung đã đọc | Ghi căn cứ, logic suy luận và mức bất định; không gọi là công bố trực tiếp |
| UNDISCLOSED | Đã kiểm tra nguồn nhưng không đủ chi tiết | Ghi thông tin thiếu và ảnh hưởng tới reproduction; không tự điền như method gốc |
| EXTENSION | Dự án thiết kế thêm hoặc thay đổi | Ghi rationale, phạm vi khác paper và evaluation riêng |

Chưa đọc nguồn là **chưa assessed**, không tự động là UNDISCLOSED. Đối với chi tiết cần giả
định để chạy, tạo requirement EXTENSION/INFERRED phù hợp, liên kết requirement UNDISCLOSED ban
đầu và mô tả chênh lệch. Không gán hai provenance mơ hồ cho cùng một requirement; tách hàng.

## Tổ chức package

Copy [template](../../research/templates/paper/README.md) sang `research/papers/<paper_id>`;
điền metadata và registry đồng nhất. Template nhóm các phần ngắn vào tài liệu có chủ đề:
overview, technical spec, experimental setup, traceability, reproduction, insights/integration.
Các nhóm thông tin bắt buộc được map tại README template; chỉ tách file khi nội dung đủ lớn.
Không tạo hàng loạt Python module rỗng.

Public adapter của paper chỉ được thiết kế sau khi đọc spec. Không dùng shared contracts để
áp đặt taxonomy hoặc cognitive schema lên paper; schema đặc thù đặt trong package. Không import
paper khác. Utilities trung lập chỉ chia sẻ khi không đổi semantics của reproduction.

## Traceability và kết quả

Mỗi technical requirement có ID, mô tả, source section, page/figure/table, provenance,
implementation location, verification method, status và notes. Dùng
[TRACEABILITY_MATRIX.md](../../research/templates/paper/docs/TRACEABILITY_MATRIX.md).
EXPLICIT không được ghi nếu thiếu locator; IMPLEMENTED không được ghi nếu thiếu code/test evidence.

Tách năm loại thông tin:

- **Paper-reported results:** số liệu tác giả công bố, kèm table/setting và source version.
- **Our experimental results:** chỉ từ run thực tế, có run ID, config, dataset và artifacts.
- **Expected results:** hypothesis trước thực nghiệm, không được trình bày như đo lường.
- **Synthetic examples:** dữ liệu/outputs minh họa hoặc test, gắn nhãn synthetic.
- **Implementation assumptions:** lựa chọn để triển khai, nêu provenance và ảnh hưởng fidelity.

Danh sách tài nguyên có trạng thái `not_assessed`, `available`, `restricted`, `unavailable`
hoặc `undisclosed`. Phân biệt chưa tìm hiểu với xác nhận tác giả không công bố. Không sao chép
toàn văn/tài nguyên vào repository khi chưa rõ quyền sử dụng.
