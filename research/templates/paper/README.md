# Research Package Template

Đây là **template chưa điền**, không phải paper implementation. Dùng cho paper mới sau khi
được giao nhiệm vụ; không tạo package của cả catalog trong Phase 0.

## Cách sử dụng và trách nhiệm

Copy thư mục này sang `research/papers/<paper_id>`, thay `replace_me` và metadata, điền nguồn gốc
trước khi viết method. Ví dụ PowerShell tại root:

```powershell
Copy-Item -LiteralPath research/templates/paper -Destination research/papers/<paper_id> -Recurse
```

`<paper_id>` là placeholder phải thay trước khi chạy. Kiểm tra đích chưa tồn tại để bảo toàn
công việc khác. Registry `package_path` chỉ được điền khi package thật đã tạo. Chưa thêm uv
member đến khi có code cần install; không dùng pyproject/Python module rỗng làm placeholder.

## Bản đồ nhóm tài liệu

Các nhóm ngắn được hợp nhất có chủ đích; mỗi nhóm yêu cầu vẫn có nơi lưu rõ ràng:

| Nhóm thông tin yêu cầu | Tài liệu/section trong template |
| --- | --- |
| Nguồn, version, metadata | `paper.yaml`, `references/README.md`, `docs/PAPER_OVERVIEW.md` |
| PAPER_SUMMARY, RESEARCH_PROBLEM | `docs/PAPER_OVERVIEW.md` |
| TECHNICAL_SPEC, ARCHITECTURE, COMPONENTS, DATA_SCHEMA | `docs/TECHNICAL_SPEC.md` |
| MODELS_AND_PARAMETERS, DATASET, EXPERIMENTAL_SETUP, EVALUATION_METRICS | `docs/EXPERIMENTAL_SETUP.md` |
| IMPLEMENTATION_PLAN, IMPLEMENTATION_STATUS | `docs/IMPLEMENTATION.md` |
| TRACEABILITY_MATRIX | `docs/TRACEABILITY_MATRIX.md` |
| REPRODUCTION_GUIDE, PAPER_RESULTS, OUR_RESULTS | `docs/REPRODUCTION_GUIDE.md` |
| LIMITATIONS, RESEARCH_INSIGHTS, PRODUCT_INTEGRATION | `docs/INSIGHTS_AND_INTEGRATION.md` |

## Nội dung và phụ thuộc

Được đặt method riêng của paper, prompts có nguồn, schemas đặc thù, configs, examples,
experiments, tests và artifact instructions. Không đặt code paper khác, app hoặc product logic.
Phụ thuộc contracts/shared/provider interfaces; không phụ thuộc research implementation khác
hoặc product pipelines. Điền danh sách implemented/not implemented, resources chưa công bố,
deviations và reusable candidates bằng evidence, không xem danh sách rỗng là đã kiểm tra hết.

## Mở rộng

Tách tài liệu khi nội dung đủ lớn; giữ link map và source locators. Đọc
[paper guide](../../../docs/research/PAPER_IMPLEMENTATION_GUIDE.md),
[reproducibility](../../../docs/research/REPRODUCIBILITY_POLICY.md) và nested AGENTS trước sửa.
Khi copy sang paper, sửa các relative links trỏ policy thành `../../../docs/...` nếu cần;
template và paper package cùng có độ sâu ba cấp tính từ root nên các link policy hiện có dùng được.
