# Git/release/deployment rule — user authorization 2026-11-30

User đã yêu cầu commit/push refocus lên develop, merge vào main và deploy main lên VPS
103.77.243.59, domain scammind.pacevant.live. Được dùng local .env để tạo runtime environment
trên VPS, chạy native/systemd, dùng lại Nginx, tắt website/service PaceVant cũ nhưng giữ source/
configuration để rollback. Được smoke nhỏ thực tế để xác minh deployment; không benchmark/load test.
Authorization này supersede no-push/no-deploy/no-runtime của đợt refocus trước cho lần deploy này.

**Quy tắc lâu dài:** khi user yêu cầu push code, commit/push develop rồi merge và push main.
Main là deployment branch. Không auto-deploy khi push/merge, không auto-pull/restart trên VPS.
Chỉ SSH pull main và cập nhật deployment khi user yêu cầu deploy/redeploy rõ ràng. Không Docker.
Không commit secrets; SSH credentials ở ignored local/deploy/.env.vps, product env local .env,
runtime env server /etc/scammind/runtime.env. Không in values hoặc đưa credentials vào Git URL/log.
Xem docs/deployment/GIT_RELEASE_WORKFLOW.md và NATIVE_DEPLOYMENT.md.

# Demo UI refinement ngày 2026-11-30 — current source

User yêu cầu bỏ checkbox/thông báo consent rườm rà trong demo. Personal gửi ngay; Simulator
đi từ hành động kiểm tra sang AI khi entry yêu cầu, không còn AI_CONSENT screen. Client gửi
consent=true theo API hiện hữu, partner_consent=false; không coi technical flag này là bằng
chứng informed consent. Real partner vẫn chịu trách nhiệm consent theo contract. Giữ lựa chọn
chia sẻ hội thoại/evidence, owner token, delete, server payment controls và ngân sách API.
Integration ưu tiên B2B2C/partner ownership, technical reference thu gọn. Chat/Simulator fit
visual viewport, nội dung dài cuộn bên trong; tình huống mobile mở dialog. Build/ESLint và
static browser fixtures ở 11 kích thước, không API/SQL/inference/VPS hoặc test suite mới.
Xem docs/validation/MOBILE_DEMO_REFINEMENT.md. Chưa commit/push/deploy thay đổi UI này;
deployment live vẫn 7eaa876. Quy tắc Git/deployment bên trên tiếp tục áp dụng.

# Product refocus ngày 2026-11-30 — previous scope

Master Product Refocus + strict B2B2C addendum supersede các instruction visual-only cũ khi
chúng mâu thuẫn. Theo ADR-0015: Mock Partner demo-only (server JSON fixtures, HMAC receipt),
Integration API, ScamMind Core. Không financial database/fraud detector/payment engine.
Payment status độc lập receiver status, partner hard block không bị AI/browser thay đổi.
Hai UI chung Core/JointTurn. Normal/quick screen zero LLM, không mở AI session; API consent
và report sharing riêng; demo UI mới được mô tả bên trên. Không đưa role/hidden story/truth vào LLM.
Source docs: architecture/SYSTEM_ARCHITECTURE.md, SANDBOX_ARCHITECTURE.md và API_CONTRACT.md.
Revision này chỉ frontend build, source lint/type checking và static authoring screenshots;
không test suite mới/cũ, SQL/paid inference, benchmark, provisioning/reset, quota reset, đổi
key/model/DSN, deploy, đổi nhánh hoặc push. Giữ develop và `.env`. Review/acceptance pending:
docs/validation/COGNITIVE_DEFENSE_REVIEW.md. Không báo production/live validated từ static preview.


# UI task ngày 2026-11-30

Visual authority hiện tại: docs/validation/SAVED_HTML_DESIGN_REVIEW.md + docs/frontend/DESIGN_SYSTEM.md.
User cung cấp HTML MoMo để tham khảo, đã chỉnh palette/chapters/header/font. Artwork conversation-glass
là hình mới riêng cho ScamMind; không đưa proprietary embedded MoMo assets vào repo. Display Nunito700
OFL, body Be Vietnam Pro. Chỉ build và xem screenshot, không chạy thêm tests theo yêu cầu user.

UI đã refactor trên develop theo docs/frontend/DESIGN_SYSTEM.md, COMPONENTS.md và PERFORMANCE.md.
Đọc thêm apps/web/AGENTS.md. Tokens runtime ở apps/web/tokens.css; primitives ở components.js/css.
client.js là common entry, Simulator lazy. Có optional esbuild static build trong apps/web/dist;
không sửa/commit generated output. PowerShell launcher build lại nếu đã cài scripts/frontend tools.
User yêu cầu không chạy thêm tests ở lượt visual polish cuối; đã build và xem screenshots, metrics
trong report là trước polish. Không tự chạy lại suite chỉ để cập nhật số.
Đợt UI không gọi inference thật; backend chỉ thay static-root selection/cache headers cho assets,
giữ API/session/database/auth/LLM contracts. Actual numbers ở docs/validation/UI_SYSTEM_REVIEW.md.
Không tự mở live benchmark hoặc API run mới để kiểm UI.

# Product task scope ngày 2026-11-29

User đã yêu cầu snapshot lên main, tạo develop và tiếp tục tối ưu demo với API thật, cache,
readability/adaptive suggestions, bỏ entry report và profile VPS 2 vCPU/3 GB/30 GB/200 Mbps.
Main snapshot 24cbf7b đã push; nhánh phát triển hiện tại develop. VPS dự kiến Việt Nam/Singapore,
database hiện US East. Chưa có host để deploy, không chạy Docker.
User cho phép mở rộng live testing; đợt hiện tại đã dùng 23 inference attempts mới (18 qua
live-test ledger, 5 qua native browser runtime). Không reset ledger. Profile smoke ceiling
64 attempts/1,50 USD, runtime LIVE_TEST_ENABLED=false; không tự chạy lại benchmark hoặc đợt live
mới chỉ vì còn quota. Kết quả/failures/rechecks tại docs/validation/VPS_DEMO_REVIEW.md.
Runtime joint một call + SSE; memory rate/cache một worker; bounded queue và SQL budget giữ nguyên.
.env giữ secrets, không in values. Product code tại pipelines/scammind và apps/api/web, không
import research implementation. ADR-0014 supersede các phần chat/performance tương ứng ADR-0013.
Trạng thái tại docs/IMPLEMENTATION_STATUS.md.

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
