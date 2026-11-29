# Product task scope ngày 2026-11-29

Master prompt ban đầu cho phép product MVP, PostgreSQL và live smoke 30 attempts/0,50 USD.
Yêu cầu ngày 2026-11-29 tiếp tục cho phép context dài, kiến trúc nhanh, benchmark-informed
cases, API thật và nới frequency limits. Đợt mở rộng chọn tối đa 12 calls mới sau mốc 30,
giữ trần tiền 0,50 USD; đã dùng hết 12 calls. Không tự mở thêm đợt live test.
Code tại pipelines/scammind và apps/api/web. ADR-0009 ghi adaptation scope. Không import research runtime.
.env giữ secrets, không in values. Live lifetime counter giữ qua mọi lần chạy. Runtime joint một call + SSE, rate_limit_backend=memory, một worker native. Live-test ledger
hiện 40 attempts; hai browser smoke calls dùng runtime normal, nằm ngoài live-test counter.
Không reset ledger. Profile smoke cap 42, runtime LIVE_TEST_ENABLED=false. Xem docs/validation/PRODUCTION_READINESS_REVIEW.md.
Trạng thái và outstanding tasks tại docs/IMPLEMENTATION_STATUS.md.

# Quy tắc dành cho AI Coding Agents

Frontend TechDay chạy cùng origin tại `apps/web`. Khi sửa UI, đối chiếu `docs/architecture/FRONTEND.md`, token và provenance tại `design-reference/momo-techday-2026`. Chỉ dùng hình và font sản phẩm trong web root. Tài nguyên chụp từ MoMo giữ cục bộ, không đóng gói. Browser review dùng API giả lập trong test và giữ backend thật ở runtime.

## Phạm vi và nguồn tham chiếu

Áp dụng cho toàn repository; đọc thêm AGENTS.md trong thư mục đang sửa.
Yêu cầu trực tiếp của người dùng quyết định phạm vi công việc. Foundation Phase 0 đã hoàn tất;
Phase 1 CASE offline đã được yêu cầu và triển khai trong research/papers/01_case.
SCRIPTMIND offline research được triển khai riêng trong research/papers/scriptmind;
full data/model experiments và product integration chưa được thực hiện.
PreScam defensive offline research nằm trong research/papers/prescam; native source/version,
public supplement cohort mismatch và optional model scaffolds được ghi riêng, chưa live evaluation.
Multi-Level Alignment offline nằm trong research/papers/making_sense_of_scams; bốn công thức và
experiment infrastructure đã implement, original experiments/human study chưa reproduce.
Không tự mở live evaluation, paper khác, API hoặc product integration ngoài nhiệm vụ được giao.
Tài liệu giải thích bằng tiếng Việt. Component, model, algorithm, class, function, variable,
API contract, JSON field, configuration key và section của paper giữ tiếng Anh.

## Before making changes

1. Đọc file này và [docs/INDEX.md](docs/INDEX.md).
2. Xác định phạm vi nhiệm vụ, trạng thái hiện tại trong [PLANS.md](PLANS.md).
3. Chỉ đọc tài liệu và code liên quan; không cần đọc mọi paper hoặc toàn repository.
4. Kiểm tra module, interface và contract đã có; ưu tiên tái sử dụng.
5. Xác định tài liệu chịu ảnh hưởng trước khi sửa code.
6. Kiểm tra Git diff và bảo toàn thay đổi của người dùng; không reset hoặc ghi đè công việc khác.

## During implementation

- Tuân thủ [dependency rules](docs/architecture/DEPENDENCY_RULES.md); shared packages không
  import research, pipelines hoặc apps. Paper không import implementation của paper khác.
- Viết code rõ ràng, tên tiếng Anh, type hints đầy đủ; giữ abstraction ở mức nhu cầu đã chứng minh.
- Không hard-code secrets, model IDs hoặc tham số có thể cấu hình trong business logic.
  Fixture ID và dữ liệu synthetic được khai báo rõ trong test/example là ngoại lệ có chủ đích.
- Không tự ý thay đổi public interface. Khi nhiệm vụ đã yêu cầu thay đổi, cập nhật contract,
  caller, test, tài liệu và ADR nếu có breaking change; nếu ngoài phạm vi thì ghi đề xuất trước.
- Không duplicate implementation hoặc sửa module không liên quan.
- Fake/mock chỉ dùng phát triển và test; không trình bày như production hoặc kết quả nghiên cứu.
- Không phát minh số liệu, test result hay chi tiết paper chưa công bố.
- Mọi yêu cầu paper phải gắn EXPLICIT, INFERRED, UNDISCLOSED hoặc EXTENSION và có traceability.
  Không đưa giả định vào code mà không ghi lại. UNDISCLOSED là thiếu thông tin, không phải
  giấy phép tự điền chi tiết. Xem [research fidelity](docs/research/PAPER_IMPLEMENTATION_GUIDE.md).
- Không tự thêm LangChain, LangGraph, vector database, microservices, DB hoặc hạ tầng phức tạp.
- Trước khi tích hợp paper vào sản phẩm, phải có evaluation và ADR chấp nhận promotion.

## Documentation synchronization — bắt buộc

Trong cùng một thay đổi, cập nhật tài liệu chịu ảnh hưởng khi thêm module, sửa kiến trúc,
interface, schema, configuration, thuật toán, pipeline hoặc hành vi quan trọng; khi implement
paper hoặc cải tiến phương pháp cũng áp dụng. Tài liệu phải mô tả implementation thực tế và
đánh dấu rõ phần proposed. Chỉ cập nhật tài liệu liên quan; không viết lại hàng loạt.
Không đánh dấu hoàn thành khi code và documentation chưa nhất quán.
Xem [documentation policy](docs/development/DOCUMENTATION_POLICY.md).

## Testing policy

- Chạy unit test nhỏ liên quan trực tiếp; dùng FakeLLMProvider, không gọi API model thật mặc định.
- Không chạy benchmark lớn, tải dataset, fine-tune, load test, costly E2E hoặc live evaluation
  khi chưa được yêu cầu. Không đưa secrets hoặc hội thoại thật vào fixture/log.
- Không chạy full suite cho mọi sửa nhỏ. Mở rộng kiểm tra khi shared contracts, nhiều module
  hoặc hành vi quan trọng thay đổi. Foundation suite hiện nhỏ nên chạy toàn bộ cho Phase 0.
- Chạy Ruff và mypy tương ứng với vùng sửa. Không báo test passed nếu chưa thực sự chạy.
- Test fail phải được sửa hoặc báo rõ nguyên nhân; không che bằng skip không có lý do.

## End of task

1. Đối chiếu code, docs và configuration; xem diff và tránh file phát sinh ngoài ý muốn.
2. Cập nhật implementation status, registry hoặc roadmap khi tiến độ thay đổi.
3. Liệt kê file quan trọng đã tạo/sửa và những kiểm tra thực sự đã chạy cùng kết quả.
4. Ghi rõ test chưa chạy, assumptions, limitations và outstanding tasks.
5. Gợi ý bước tiếp theo theo trạng thái repository; không tự bắt đầu Phase tiếp theo.

## Lệnh tham chiếu

```powershell
uv sync --locked --all-packages
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked python scripts/offline_smoke.py
```
