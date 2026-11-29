# Data flow

Product từ 2026-11-29 có API → ownership/rate limit → state → intelligence → grounding → policy →
conversational defense → safety → persistence → web. [Product architecture](SYSTEM_ARCHITECTURE.md)
và [ADR-0009](../decisions/0009-scammind-product-mvp.md) mô tả implementation và các phần pending.
Các luồng research dưới đây là độc lập. DeepSeek Flash live smoke có 12 calls thành công, giới hạn quality ghi trong smoke report.

PreScam có defensive offline flow report→privacy gate→fake extraction/structuralization/reflection→
evidence validation/audit→normalized export. Prefix scoring/boundary/defensive hypotheses và
saved-prediction metrics là research paths riêng,không product orchestration hoặc continuation
generation. [Architecture](../../research/papers/prescam/docs/architecture.md).

SCRIPTMIND có luồng research riêng: native/fixture loader → shared-provider CSIT → strict parser →
ID-aligned metrics/mock judge. SBS và cognitive statistics là analysis paths riêng; không kết
nối CASE hoặc product. [Chi tiết](../../research/papers/scriptmind/docs/DATA_FLOW.md).

## Luồng đang chạy trong Phase 0

```mermaid
sequenceDiagram
    participant CLI as offline_smoke.py
    participant YAML as configs/models/fake.yaml
    participant Contract as Pydantic contracts
    participant Provider as LLMProvider / FakeLLMProvider
    CLI->>YAML: safe_load UTF-8
    CLI->>Contract: validate ModelConfiguration và ModelRequest
    CLI->>Provider: await generate_structured(request, FixtureOutput)
    Provider->>Provider: lấy scripted JSON theo FIFO
    Provider->>Contract: model_validate_json trên response schema
    Provider-->>CLI: FixtureOutput
    CLI-->>CLI: in JSON synthetic_fixture
```

Đây là kiểm tra config/import/DI/validation, không có suy luận AI, kết nối mạng hoặc detector.
`generate` trả ModelResponse; `generate_structured` trả instance của schema caller cung cấp.
Không có retry, sửa JSON, fallback hoặc lưu hội thoại ra ổ đĩa.

Phase 1 đã có luồng CASE offline riêng: Generator/Safety song song → Decision Logic → memory
transcript → explicit async batch → validated CASE subset → memory intelligence/JSON export.
Sơ đồ/sequence/error boundaries chính xác tại [CASE architecture](../../research/papers/01_case/docs/ARCHITECTURE.md).
Không có real model hoặc Google downstream enforcement; các luồng research/product chung bên
dưới vẫn là định hướng, không vì CASE demo mà trở thành product implementation.

## Luồng nghiên cứu và sản phẩm dự kiến

```mermaid
flowchart LR
    Source[Nguồn có quyền sử dụng] --> Manifest[Dataset manifest + split]
    Manifest --> Experiment[Experimental pipeline + frozen config]
    Experiment --> Method[Paper adapter / baseline]
    Method --> Provider[Injected LLMProvider]
    Method --> Artifacts[Run artifacts có provenance]
    Artifacts --> Eval[Evaluation riêng biệt]
    Eval --> Decision[ADR promotion]
    Decision --> Capability[Reusable capability]
    Capability --> Product[Product pipeline]
    Product --> App[API / UI hỗ trợ quyết định]
```

Sơ đồ trên là thiết kế định hướng. Product không gọi research implementation trực tiếp;
ADR chuyển giao tạo capability/adapter với interface được chấp nhận. Input thiếu dữ liệu
không được tự biến thành ngữ cảnh đã biết. Hội thoại rỗng có thể biểu diễn chưa có hội thoại,
nhưng không tự chứng minh mục đích giao dịch hoặc context mode.

## Trách nhiệm, lý do và mở rộng

Contracts validate cấu trúc, không xác nhận tính đúng của nội dung. EvidenceReference giải
tham chiếu vào text gốc để kiểm tra span; không tự kết luận bằng chứng là dấu hiệu scam.
Dataset loader và pipeline tương lai phải giữ ID, nguồn và giới hạn quyền sử dụng; text có PII
không được log mặc định. Retention, redaction và product response cần thiết kế khi có app/data
thật; chưa có storage hoặc logging pipeline để cam kết các hành vi này.
