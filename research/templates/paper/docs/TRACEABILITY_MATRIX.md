# Traceability Matrix Template

Mỗi technical requirement một hàng. Matrix đang rỗng có chủ đích: chưa đọc paper và không có
yêu cầu phương pháp nào được gán provenance.

| Requirement ID | Technical Requirement | Source Section | Source Page / Figure / Table | Provenance | Implementation Location | Verification Method | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Requirement ID dùng `<paper_id>-REQ-001` sau khi thay placeholder. Provenance chỉ nhận
EXPLICIT, INFERRED, UNDISCLOSED hoặc EXTENSION. Status: `identified`, `specified`, `implemented`,
`verified`, `blocked`, `not_applicable`; nêu lý do cho hai trạng thái cuối.

Source Section và locator phải trỏ tới source/version được pin. EXPLICIT cần locator trực tiếp;
INFERRED cần logic suy luận; UNDISCLOSED ghi phạm vi đã kiểm tra và gap; EXTENSION ghi thiết kế
dự án và source là project decision nếu không xuất phát paper. Không biến chưa assessed thành
requirement đã xác nhận.

Implementation Location là path:symbol; Verification Method là test ID/procedure/report. Chỉ
`verified` khi có verification thực chạy và evidence. Notes ghi assumptions, deviations và
liên kết requirement liên quan. Thay paper version phải review lại mọi locator và status.
