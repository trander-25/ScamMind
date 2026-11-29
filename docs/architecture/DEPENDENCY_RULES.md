# Dependency rules

## Bối cảnh và lựa chọn

Mục tiêu là giữ fidelity của paper và tránh shared package bị gắn vào một sản phẩm. Dependency
ở đây bao gồm Python imports, dependency trong pyproject và coupling tới đường dẫn nội bộ.
Không lách ranh giới bằng dynamic import hoặc đọc file source của layer khác.

## Ma trận cho phép

Các dependency chuẩn/thư viện bên ngoài tối thiểu được phép theo trách nhiệm module.

| Consumer | Có thể phụ thuộc | Không được phụ thuộc |
| --- | --- | --- |
| contracts | Pydantic, standard library | provider, shared, capabilities, research, pipelines, apps |
| llm_providers | contracts, vendor SDK khi có nhiệm vụ cụ thể | capabilities, research, pipelines, apps |
| shared | contracts và thư viện trung lập cần thiết | research, capabilities, pipelines, apps |
| capabilities | contracts, shared, provider interfaces; capability khác qua public interface nếu không có cycle | research implementation, pipelines, apps |
| một paper | contracts, shared, provider interfaces và code của chính paper | implementation paper khác, product pipeline, apps |
| baselines | contracts, shared, provider interfaces | paper implementation, product, experimental, apps |
| experimental | papers qua public adapters, capabilities, baselines, infrastructure | apps, product pipeline internals |
| scammind | capabilities đã được ADR chấp nhận, baselines, contracts, infrastructure | research, experimental, apps |
| api/web | scammind và public contracts | research implementation, experimental internals |
| research_lab | experimental và evaluation entry points | product internals; không tự viết lại paper logic |
| evaluation | public method/pipeline interfaces, contracts, neutral infrastructure | apps; không để method phụ thuộc ngược evaluation runner |

Reusable capability không import research sau promotion; có thể trích xuất logic trung lập với
traceability hoặc reimplement theo contract, giữ bản reproduction riêng. Paper có thể nhận adapter
trung lập qua DI nhưng mọi thay thế ảnh hưởng fidelity phải ghi rõ và kiểm chứng trước.

## Composition và Dependency Injection

Composition root của app/experiment chọn config và tạo adapter, sau đó inject `LLMProvider` vào
consumer. Business logic không tạo Gemini/OpenAI client hoặc chọn model ID cố định. Phase 0 có
composition root minh họa tại `scripts/offline_smoke.py`, chỉ tạo FakeLLMProvider.

## Kiểm soát và thay đổi

Hiện có package manifest tối thiểu và test AST cho hai packages thực tế. Chưa có enforcement
framework cho các vùng chưa có code; reviewer phải đối chiếu bảng này khi thêm module.
Breaking boundary cần ADR nêu nhu cầu, phương án thay thế, caller bị ảnh hưởng và migration;
không sửa ma trận chỉ để hợp thức hóa import vô tình.

## Hướng mở rộng

Khi có nhiều package thật, mở rộng boundary tests theo import roots thực tế. Tránh tạo abstraction
hoặc dependency checker phức tạp để bao phủ code chưa tồn tại.
