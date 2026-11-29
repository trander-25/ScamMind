# Documentation policy

Documentation là giao diện làm việc cho developer và AI agents. Mỗi thay đổi module, architecture,
public interface, schema, configuration, thuật toán, pipeline hoặc hành vi quan trọng phải cập
nhật tài liệu liên quan trong cùng lần thay đổi. Implement hoặc cải tiến paper cũng bắt buộc
traceability/status đồng bộ. Không hoàn thành khi mô tả cũ còn mâu thuẫn code.

| Thay đổi | Tài liệu cần đối chiếu |
| --- | --- |
| Thêm module/member | README module, docs/modules, repository structure, INDEX, PLANS |
| Sửa schema/interface | DATA_CONTRACTS, module spec, example/config/callers, ADR khi breaking |
| Sửa boundary | DEPENDENCY_RULES, MASTER_ARCHITECTURE, ADR |
| Sửa config/dependency | CONFIGURATION_GUIDE, TECH_STACK, reproducibility record nếu liên quan |
| Triển khai paper | Paper technical spec, traceability, status, registry và reproduction guide |
| Promotion/pipeline | Integration decision, pipeline docs/config, evaluation evidence, roadmap |

Tài liệu giải thích bằng tiếng Việt, giữ thuật ngữ và API names tiếng Anh. Viết lý do quyết
định, giới hạn và quan hệ giữa các thành phần; không chỉ liệt kê thuật ngữ. Phân biệt implemented,
planned và unknown. Diagram phải ghi rõ đang thể hiện code hiện có hay kiến trúc dự kiến.

Nguồn ngoài phải có URL/version và locator khi dùng làm yêu cầu; không trích dẫn source không
đọc. Tách paper-reported, our experimental, expected, synthetic và assumptions. Giữ một nguồn
chuẩn cho mỗi nội dung; link tới thay vì chép nhiều bản dễ lệch. ADR giữ lịch sử quyết định:
đánh superseded và link ADR mới, không âm thầm viết lại rationale cũ.

Review chỉ docs bị ảnh hưởng. Root INDEX định tuyến tới tài liệu chuyên biệt; root README
không chứa mọi chi tiết. Markdown link nội bộ dùng relative path để repository portable.
