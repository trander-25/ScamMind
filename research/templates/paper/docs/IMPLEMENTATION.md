# Implementation plan và status

## IMPLEMENTATION_PLAN

1. Xác minh source/version/resources; lập paper overview và technical requirements.
2. Hoàn tất traceability và đánh giá fidelity gaps; chọn scope reproduce rõ ràng.
3. Thiết kế public adapter tối thiểu, implementation và tests theo requirement IDs.
4. Chạy reproduction theo budget được giao; lưu run metadata và báo cáo deviations.

Đây là hướng dẫn cho package tương lai, không phải nhiệm vụ đang được thực thi trong Phase 0.

## IMPLEMENTATION_STATUS

Trạng thái template: `queued`, chưa có technical spec được xác nhận hoặc method code.

| Nhóm | Hiện trạng | Evidence / blocker |
| --- | --- | --- |
| Implemented components | Chưa có | Template không chứa method |
| Not implemented | Chưa xác định danh sách components | Cần đọc paper trước |
| Resources | not_assessed | Không suy ra unavailable/undisclosed |
| Deviations / assumptions | Chưa có quyết định implementation | Cần traceability |
| Tests / experiments | Chưa chạy | Không có method để kiểm tra |

Đồng bộ `paper.yaml`, registry và tài liệu khi trạng thái thay đổi. `implemented` không đồng
nghĩa reproduced/evaluated hoặc được chấp nhận vào product.
