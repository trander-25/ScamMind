# Research workflow

Mục tiêu là tái hiện có kiểm chứng trước khi chọn thành phần cho sản phẩm. Registry quản lý
catalog và trạng thái; paper package quản lý method, assumptions và artifacts. Phase 0 có catalog
ban đầu; Phase 1 đã thêm [CASE offline package](../../research/papers/01_case/README.md). Status
implemented của CASE chỉ nói offline architecture/schema, experimental_reproduction vẫn not_run.

1. **Intake:** xác minh canonical source, version, authors, ngày truy cập và quyền sử dụng.
   Khởi tạo từ `research/templates/paper` và thêm registry entry; không coi abstract là full spec.
2. **Specification:** đọc paper đã pin version; ghi bài toán, components, schemas, models,
   datasets, setup và metrics. Lập requirement IDs, source locators, provenance và unknowns.
3. **Planning:** xác định phần có thể reproduce, phần thiếu tài nguyên, các extension riêng
   và tiêu chí verification. Không ép một policy briefing thành executable ML benchmark.
4. **Implementation:** viết code riêng trong paper, inject provider trung lập, test nhỏ theo
   requirement. Giữ original reproduction tách khỏi extension configs/experiments.
5. **Reproduction:** chạy theo setup có quyền sử dụng và budget được yêu cầu; lưu run records,
   config, versions, split và artifacts. Đánh giá mức fidelity cùng khoảng trống.
6. **Comparison:** dùng evaluation protocol chung khi task/dataset thực sự tương thích; không
   so sánh điểm khác task hoặc khác split như cùng thước đo.
7. **Promotion:** chỉ đề xuất capability khi đã có bằng chứng và ownership rõ; ADR là gate
   trước product integration, không sửa bản reproduction để phục vụ product âm thầm.

Registry statuses: `queued`, `specified`, `implementing`, `implemented`, `evaluated`, `archived`.
`implemented` là code theo spec đã xác định, không đồng nghĩa đạt kết quả paper. Integration
status riêng: `not_assessed`, `candidate`, `accepted`, `rejected`; accepted cần ADR/evidence.
Nếu bị thiếu tài nguyên, giữ status hiện tại và ghi blockers; không suy ra tài nguyên chưa
công bố khi mới chỉ chưa kiểm tra nguồn. Xem [paper guide](PAPER_IMPLEMENTATION_GUIDE.md).
