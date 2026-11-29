# Master architecture

## Bối cảnh

Nhiều paper sẽ được triển khai, so sánh và có thể kết hợp. Nếu sửa bản reproduction trực tiếp
để phục vụ sản phẩm, khó biết hành vi đến từ paper hay từ thiết kế bổ sung. Kiến trúc vì vậy
tách quyền sở hữu phương pháp khỏi orchestration và các adapter kỹ thuật.

## Quyết định thiết kế và trách nhiệm

Bảng dưới là snapshot foundation Phase 0. Hiện Phase 1 đã thêm CASE offline package tại
research/papers/01_case, dùng shared providers/contracts, memory state và async batch cục bộ;
không thêm global experimental/product pipeline hay promoted capability. Xem
[CASE architecture](../../research/papers/01_case/docs/ARCHITECTURE.md) và ADR-0005.
SCRIPTMIND cũng là research member độc lập, reuse shared providers/contracts; native normalization,
metrics/statistics, CSED schemas và config dry-run nằm cục bộ. Không product integration hoặc
promotion; xem [architecture](../../research/papers/scriptmind/docs/ARCHITECTURE.md), ADR-0006.

| Lớp | Vai trò | Trạng thái Phase 0 |
| --- | --- | --- |
| Research implementations | Tái hiện paper, giữ assumption và traceability cục bộ | CASE/SCRIPTMIND/PreScam/Alignment offline |
| Shared infrastructure | Contracts, provider adapters; utilities khi có nhu cầu | Contracts, protocol, fake có code |
| Reusable capabilities | Năng lực có trách nhiệm ổn định đã được chọn từ thực nghiệm | Chưa có |
| Experimental pipelines | Ghép strategies, điều phối experiment có version | Chưa có |
| Product pipelines | Chính sách ScamMind với đầu vào, đầu ra và giới hạn sản phẩm | pipelines/scammind, ADR-0009/0010 |
| Applications | Transport/UI và composition root | FastAPI và native web, live verified |
| Evaluation | Dataset protocol, metrics, evaluators và reports | Chỉ policy |

PreScam là member research riêng, native schemas/adapters và defensive offline flow dùng
shared contracts/providers. Optional numeric/training dependencies không làm default thành
GPU/model runtime; không promote capability hoặc nối cross-paper pipeline.
[PreScam architecture](../../research/papers/prescam/docs/architecture.md) / ADR-0007.

## Dependency graph dự kiến

Mũi tên biểu diễn **phụ thuộc code được phép**, không phải data flow hay code đã tồn tại.

```mermaid
flowchart TD
    API[apps/api, apps/web] --> Product[pipelines/scammind]
    Lab[apps/research_lab] --> Experimental[pipelines/experimental]
    Experimental --> Papers[research/papers: từng paper độc lập]
    Experimental --> Capabilities[packages/capabilities]
    Experimental --> Baselines[pipelines/baselines]
    Product --> Capabilities
    Product --> Baselines
    Papers --> Infra[packages/llm_providers, packages/shared]
    Capabilities --> Infra
    Baselines --> Infra
    Infra --> Contracts[packages/contracts]
    Papers --> Contracts
    Capabilities --> Contracts
    Product --> Contracts
    Evaluation[evaluation] --> Experimental
    Evaluation --> Product
    Evaluation --> Contracts
```

## Áp dụng các nguyên tắc

Separation of Concerns nằm ở quyền sở hữu: paper chịu fidelity, provider chịu I/O, pipeline
chịu phối hợp, app chịu giao diện, evaluation chịu phép đo. Interface-first và Contract-first
hiện thể hiện bằng Pydantic models cùng `LLMProvider` Protocol, chưa dựng trước mọi interface.

Dependency Inversion: consumer nhận protocol thay vì vendor SDK. Dependency Injection sử dụng
constructor/function parameter; không cần DI framework. Fake adapter minh họa Adapter Pattern.
Strategy Pattern hiện dùng khả năng thay đối tượng thực thi cùng protocol; chưa có strategy
registry hoặc pipeline factory vì chưa có nhiều thuật toán để lựa chọn.

Configuration-driven Development hiện giới hạn ở YAML cho model configuration và CLI đọc
config tường minh. Documentation-driven Development yêu cầu code, docs và decision thay đổi
cùng nhau. Reproducible Research dựa vào lockfile, source version, manifests, config snapshots và
experiment records; Phase 0 chỉ thiết lập policy, chưa chứng minh khả năng tái lập model thật.

## Lý do và hệ quả

Monorepo thuận tiện review contract và caller cùng một thay đổi; Modular Monolith tránh quản lý
network contracts sớm. Đổi lại, import boundary phải được giữ trong review và test cục bộ,
vì directory tự nó không ngăn import sai. Chưa cài boundary framework hoặc tách services.
Workspace dùng chung lock nên các dependency phải tương thích; khi paper thật cần môi trường
xung đột, ghi ADR cho môi trường riêng thay vì phá dependency chung.

## Mở rộng

Chỉ thêm capability khi có use case tái sử dụng và evaluation; chuyển qua adapter/versioned
contract theo [promotion gate](../integration/PROMOTION_GATE.md). Chỉ xem xét service boundary
khi có nhu cầu isolation, scaling hoặc vận hành đo được. Kiến trúc không áp đặt cognitive schema,
scam taxonomy, DB hoặc model provider trước kết quả nghiên cứu.

Multi-Level Alignment là research member độc lập: shared Conversation adapter, paper-local linguistic
protocols, bốn formulas/EMA và offline experiments/human evaluation. Không LLM hoặc product coupling;
[spec](../../research/papers/making_sense_of_scams/docs/methodology.md) / ADR-0008.
