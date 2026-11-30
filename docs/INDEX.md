[Audit luồng giao dịch](validation/TRANSACTION_FLOW_AUDIT.md) — nhãn người nhận, quyền ví,
điểm kích hoạt ScamMind và ma trận kiểm chứng trên bản preview.

[Ví demo và cảnh báo ba mức](validation/DEMO_WALLET_FLOW.md) — luồng chuyển tiền, bộ chọn hai cột và câu trả lời nhanh.

[Motion và spacing](validation/MOTION_AND_SPACING_REFINEMENT.md): hover/background mới,
section thoáng hơn và các mảng trắng–hồng giảm chênh lệch màu.

[Landing chapters](validation/LANDING_CHAPTER_REFINEMENT.md): fix alignment problem-flow,
chapter responsibility cùng tông; responsive VI/EN và reduced-motion visual review.

[Assessment sidebar](validation/ASSESSMENT_SIDEBAR.md): đánh giá trực tiếp bên phải khi chat,
nhóm nội dung gọn, bỏ accordion evidence; mobile giữ dialog và history drawer.

[Demo copy clarity](validation/DEMO_COPY_CLARITY.md): một selector, plain-language scenario
names, giải thích ví/đối tác/block, wallet facts rõ hơn và bỏ CTA cuối Home bị lặp.

# Current local UI refinement — 2026-11-30

[Mobile demo refinement](validation/MOBILE_DEMO_REFINEMENT.md): bỏ consent interstitial,
Integration B2B2C, footer gọn, chat/phone fit visual viewport; build/lint và static browser
review 11 kích thước. Source trên develop, chưa push/deploy; live vẫn main 7eaa876.

# Current deployment — 2026-11-30

Live: https://scammind.pacevant.live. Native systemd/Nginx/main đã deploy; real SQL/DeepSeek/SSE
và bounded HTTP/browser smoke đã xác minh. [Actual report](validation/VPS_DEPLOYMENT_2026-11-30.md)
· [Native operations](deployment/NATIVE_DEPLOYMENT.md) · [Git/deploy rule](deployment/GIT_RELEASE_WORKFLOW.md).
Các mục static-only/no-runtime bên dưới mô tả đợt refocus trước khi user cấp quyền deploy.


# Current product refocus — 2026-11-30

[Architecture](architecture/SYSTEM_ARCHITECTURE.md) · [Mock Partner/Sandbox](architecture/SANDBOX_ARCHITECTURE.md) ·
[ADR-0015](decisions/0015-cognitive-defense-partner-boundary.md) · [Demo guide](DEMO_GUIDE.md) ·
[API](api/API_CONTRACT.md) · [Cognitive evaluation proposal](research/COGNITIVE_DEFENSE_EVALUATION.md) ·
[Validation / pending runtime acceptance](validation/COGNITIVE_DEFENSE_REVIEW.md) ·
[Single-file AI context](../SCAMMIND_AI_CONTEXT.md).
Ba ranh giới B2B2C; source implemented, static/source validation only. Các report live/visual cũ
bên dưới không chứng nhận refactor mới. Không chạy hoặc push/deploy ngoài scope master mới.


# Product MVP

[ScamMind AI Context — một file tổng hợp](../SCAMMIND_AI_CONTEXT.md): nội dung UI, bốn tab demo,
kiến trúc/runtime, API, data/configuration và giới hạn; dùng để cung cấp context cho AI khác.

[Reference refinement](validation/REFERENCE_REFINEMENT.md): chọn lọc từ hai ảnh quét user cung cấp,
accent typography và chapter layout, pointer verification motif riêng. Chỉ build/visual preview.

[Product surface](validation/PRODUCT_SURFACE.md): background ảnh gốc, bỏ research chapter và
nút Tắt hiệu ứng, phone fit viewport. Chỉ build/screenshot; chưa chạy lại test hoặc native backend.
[Landing motion](validation/LANDING_MOTION.md) ghi đợt motion trước đó; reveal750/900ms giữ nguyên.

[Responsive/UX refinement](validation/UX_REFINEMENT.md): hero theo viewport, navbar fixed,
scroll reveal, history có khung, chọn scenario đơn giản và Developers hướng dẫn tích hợp.
Đã build/xem screenshot, không chạy lại test theo yêu cầu.

[Saved HTML design review](validation/SAVED_HTML_DESIGN_REVIEW.md) ghi source MoMo user cung cấp
và visual revision mới nhất: artwork gốc ScamMind, palette/style/font đối chiếu source; không retest.

[Design System](frontend/DESIGN_SYSTEM.md), [Components](frontend/COMPONENTS.md),
[Performance](frontend/PERFORMANCE.md) và [UI system review](validation/UI_SYSTEM_REVIEW.md)
là nguồn hiện hành cho frontend refactor ngày 30/11/2026. Giữ frontend thuần, có static build
và lazy Simulator; runtime/API behavior theo các ADR bên dưới.

Rà soát mới nhất tại [production readiness review](validation/PRODUCTION_READINESS_REVIEW.md)
và [native deployment](deployment/NATIVE_DEPLOYMENT.md). App chạy trực tiếp bằng Uvicorn.

[ADR-0012](decisions/0012-interactive-background-persistence.md) mô tả interactive 202/tasks,
background final save và giới hạn RAM cache một worker.

[ADR-0013](decisions/0013-joint-streaming-long-context.md) chuyển default sang joint inference,
SSE, context dài và memory rate limit. [Latency/context review](validation/LATENCY_AND_CONTEXT_REVIEW.md)
ghi actual live smoke, nguồn benchmark và giới hạn chất lượng/độ trễ.

[VPS demo review](validation/VPS_DEMO_REVIEW.md) và
[ADR-0014](decisions/0014-vps-cache-and-chat-experience.md) là trạng thái mới nhất trên develop,
theo cấu hình 2 vCPU/3 GB, khu vực Việt Nam/Singapore, cache và UX chat.

[Frontend TechDay](architecture/FRONTEND.md) mô tả component, tích hợp API, demo và phạm vi kiểm tra.

[Demo guide](DEMO_GUIDE.md) hướng dẫn giám khảo trải nghiệm bốn tab và Cold-start. [Sandbox architecture](architecture/SANDBOX_ARCHITECTURE.md) mô tả Phone Simulator, state machine, fixtures và ranh giới với API.

Đọc [status](IMPLEMENTATION_STATUS.md), [architecture](architecture/SYSTEM_ARCHITECTURE.md),
[API](api/API_CONTRACT.md), [database](database/DATABASE_SCHEMA.md),
[DeepSeek](ai/DEEPSEEK_CONFIGURATION.md), [security](security/SECURITY_MODEL.md),
[research mapping](research/RESEARCH_INTEGRATION_MATRIX.md), [setup](deployment/LOCAL_SETUP.md)
và [actual results](validation/SMOKE_TEST_RESULTS.md).

# Mục lục và định tuyến đọc tài liệu

Đây là điểm vào cho developer và AI agent. Đọc [AGENTS.md](../AGENTS.md) trước thay đổi;
chỉ đọc nhóm liên quan đến nhiệm vụ. Các tài liệu phân biệt **implemented**, **planned** và
**unknown**; không suy diễn README của một thư mục thành tính năng đang hoạt động.

| Nhiệm vụ | Tài liệu cần đọc |
| --- | --- |
| Hiểu APP scam domain hoặc thiết kế taxonomy/risk/intervention | [Domain index](domain/README.md), [Taxonomy](domain/scam-taxonomy.md), [Risk assessment](domain/risk-assessment.md), [System design](domain/system-design-principles.md) — tài liệu tiếng Anh, proposals chưa implement |
| Hiểu mục tiêu, trạng thái | [README](../README.md), [PLANS](../PLANS.md), [Phase 0 report](roadmap/PHASE_0_REPORT.md) |
| Sửa ranh giới/kiến trúc | [System overview](architecture/SYSTEM_OVERVIEW.md), [Master architecture](architecture/MASTER_ARCHITECTURE.md), [Dependency rules](architecture/DEPENDENCY_RULES.md), [ADRs](decisions/README.md) |
| Tìm vị trí đặt code | [Repository structure](architecture/REPOSITORY_STRUCTURE.md), README của vùng, [Adding a module](development/ADDING_A_MODULE.md) |
| Sửa contracts/provider | [Data contracts](architecture/DATA_CONTRACTS.md), [Data flow](architecture/DATA_FLOW.md), [Contracts module](modules/CONTRACTS.md), [LLM providers](modules/LLM_PROVIDERS.md) |
| Cài đặt/chạy kiểm tra | [Development guide](development/DEVELOPMENT_GUIDE.md), [Tech stack](architecture/TECH_STACK.md), [Testing policy](development/TESTING_POLICY.md) |
| Sửa YAML hoặc dependency | [Configuration guide](development/CONFIGURATION_GUIDE.md), [Tech stack](architecture/TECH_STACK.md), [Reproducibility](research/REPRODUCIBILITY_POLICY.md) |
| Viết code/docs bằng AI | [Coding standards](development/CODING_STANDARDS.md), [Documentation policy](development/DOCUMENTATION_POLICY.md), [AI workflow](development/AI_AGENT_WORKFLOW.md) |
| Thêm/reproduce paper | [Research workflow](research/RESEARCH_WORKFLOW.md), [Paper guide](research/PAPER_IMPLEMENTATION_GUIDE.md), [template](../research/templates/paper/README.md), [registry](../research/registry.yaml) |
| Chạy thực nghiệm | [Reproducibility](research/REPRODUCIBILITY_POLICY.md), [Evaluation policy](research/EVALUATION_POLICY.md) |
| Chọn method vào sản phẩm | [Integration guide](research/PAPER_INTEGRATION_GUIDE.md), [promotion gate](integration/PROMOTION_GATE.md) |
| Hiểu/chạy/sửa CASE | [Package index](../research/papers/01_case/README.md), [Components](../research/papers/01_case/docs/COMPONENTS.md), [Traceability](../research/papers/01_case/docs/TRACEABILITY_MATRIX.md), [Phase 1 status](../research/papers/01_case/docs/IMPLEMENTATION_STATUS.md) |
| Bước tiếp theo với CASE | [CASE Phase 1](roadmap/CASE_PHASE_1.md), [ADR-0005](decisions/0005-case-offline-reproduction.md) |

## Danh mục architecture đầy đủ

Multi-Level Alignment: [package](../research/papers/making_sense_of_scams/README.md),
[spec/architecture](../research/papers/making_sense_of_scams/docs/methodology.md),
[resources](../research/papers/making_sense_of_scams/resources/resource_catalog.md),
[traceability/status](../research/papers/making_sense_of_scams/docs/reproducibility.md),
[ADR-0008](decisions/0008-multi-level-alignment-offline.md).

PreScam: [package](../research/papers/prescam/README.md),
[paper summary](../research/papers/prescam/docs/paper_summary.md),
[resource registry](../research/papers/prescam/references/resources.yaml),
[status/traceability](../research/papers/prescam/docs/implementation_status.md),
[ADR-0007](decisions/0007-prescam-defensive-offline-reproduction.md).

SCRIPTMIND: [package/onboarding](../research/papers/scriptmind/README.md),
[paper/source mapping](../research/papers/scriptmind/docs/PAPER_CODE_MAPPING.md),
[architecture](../research/papers/scriptmind/docs/ARCHITECTURE.md),
[status/limits](../research/papers/scriptmind/docs/IMPLEMENTATION_STATUS.md),
[ADR-0006](decisions/0006-scriptmind-offline-research.md).

- [SYSTEM_OVERVIEW](architecture/SYSTEM_OVERVIEW.md): mục tiêu và phạm vi hiện tại.
- [MASTER_ARCHITECTURE](architecture/MASTER_ARCHITECTURE.md): các lớp và hướng mở rộng.
- [REPOSITORY_STRUCTURE](architecture/REPOSITORY_STRUCTURE.md): đường dẫn và workspace membership.
- [DEPENDENCY_RULES](architecture/DEPENDENCY_RULES.md): import, composition và vùng cấm.
- [DATA_FLOW](architecture/DATA_FLOW.md): luồng hiện tại so với luồng dự kiến.
- [DATA_CONTRACTS](architecture/DATA_CONTRACTS.md): validation, compatibility, schema ownership.
- [TECH_STACK](architecture/TECH_STACK.md): công nghệ đã dùng, chỉ dự kiến và lock strategy.

## Quyền sở hữu tài liệu

Tài liệu module theo code của module; policy dùng chung ở development/research;
quyết định lâu dài ở decisions; tiến độ ở PLANS và implementation status.
Nếu hai tài liệu mâu thuẫn, đối chiếu code/test và ADR đang accepted, sửa tài liệu trong cùng
thay đổi; không tự xem một đề xuất như public contract.
