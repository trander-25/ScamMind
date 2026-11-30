# Current local UI milestone — 2026-11-30

Demo UI đã tinh gọn consent, Integration B2B2C, footer và responsive chat/phone. Build/lint và
static browser review 11 kích thước, không live run mới. Source develop chưa push/deploy;
deployment hiện tại vẫn main 7eaa876. Xem docs/validation/MOBILE_DEMO_REFINEMENT.md.

# Current deployment milestone — 2026-11-30

Native deployment main lên scammind.pacevant.live hoàn tất và bounded HTTP/browser/real AI/SQL
smoke đạt; PaceVant cũ đã dừng, không xóa project. Quy tắc release được lưu trong AGENTS.md và
docs/deployment/GIT_RELEASE_WORKFLOW.md. Không tự mở benchmark/human study/P2 hoặc auto-redeploy.
Report: docs/validation/VPS_DEPLOYMENT_2026-11-30.md. Các no-deploy notes bên dưới là đợt trước.


# Product refocus 2026-11-30 — current

P0 source implemented: B2B2C boundary, zero-LLM entry, server-owned partner block/control,
policy v2, grounded CognitiveContext, intervention guidance/reconciliation, homepage/Personal/
Phone Simulator, 9 synthetic inputs, consent và server outcome. P1 documentation/integration/
operational fields và proposed evaluation protocol có trong revision này. Runtime acceptance
chưa chạy; P2 human study/multimodal/extended evaluation chưa bắt đầu. Không push/deploy.
[Review và next gates](docs/validation/COGNITIVE_DEFENSE_REVIEW.md).
Các mốc visual-only bên dưới là lịch sử trước master refocus, không mô tả scope hiện tại.


# Product MVP ngày 2026-11-29

Refinement chọn lọc từ hai ảnh quét: typography/chapter/CTA và pointer motif riêng ScamMind.
Chỉ build/xem screenshot theo yêu cầu; xem docs/validation/REFERENCE_REFINEMENT.md.

Product surface đã cập nhật theo yêu cầu: ảnh nền hero gốc, bỏ research chapter/manual control,
phone fit viewport. Chỉ build và visual preview; xem docs/validation/PRODUCT_SURFACE.md.

Landing hover/ambient motion đã bổ sung; không icon video, không đổi business flow.
Chỉ build/visual captures theo yêu cầu; native database timeout ghi tại docs/validation/LANDING_MOTION.md.

30/11 responsive/UX refinement đã implement: viewport hero, fixed navbar, scroll reveal,
history và scenario picker tinh gọn, Developers hướng dẫn tích hợp. Build/visual review,
không retest theo yêu cầu. Xem docs/validation/UX_REFINEMENT.md.

Visual revision mới dựa trên saved HTML MoMo đã implement; xem docs/validation/SAVED_HTML_DESIGN_REVIEW.md.
Không mở phase/backend work hoặc retest khi chỉ chỉnh visual theo yêu cầu hiện tại.

Ngày 30/11: refactor UI theo [Design System](docs/frontend/DESIGN_SYSTEM.md), primitives dùng
chung, route feature lazy và production static build. Bốn route đã được kiểm tra trước/sau
với Lighthouse, axe và browser fixtures. [Actual review](docs/validation/UI_SYSTEM_REVIEW.md).
Hosting/device field validation vẫn pending; không mở rộng research/backend logic.

Frontend phục vụ giám khảo có bốn tab, Phone Simulator tương tác, bảy kịch bản đầu vào và Developers portal. Sidebar hiện chỉ giữ lịch sử chat; entry report đã bỏ. [Demo guide](docs/DEMO_GUIDE.md) · [Frontend](docs/architecture/FRONTEND.md)

Interactive UX đã triển khai với một ô chat, optimistic history, 202/background tasks và kết quả
trước final SQL save. Native runtime giữ một worker; crash durability và multi-worker cần bước
thiết kế riêng theo [ADR-0012](docs/decisions/0012-interactive-background-persistence.md).

Đã bổ sung joint inference một call, authenticated SSE, long context và memory rate limit theo
[ADR-0013](docs/decisions/0013-joint-streaming-long-context.md). 35 targeted tests và nhóm live
smoke nhỏ đã chạy; latency/load SLO trên public host và evaluation chất lượng độc lập còn pending.

Audit/FraudRecon inventory, PostgreSQL/runtime role, hai agent, policy, API, web và targeted offline checks
đã implement. Live HTTP, terminal legitimate và injection recheck đã chạy. Checkpoint recovery, purge, quota atomic và browser lifecycle đã implement/verify. Screenshot ingestion,
full taxonomy và public hosting/TLS/backup validation còn pending. Xem docs/IMPLEMENTATION_STATUS.md.

# Kế hoạch phát triển

## Phase 0 — Project Foundation

Phạm vi: cấu trúc monorepo, documentation, workspace, foundational contracts, provider protocol,
fake adapter và kiểm tra offline. Không implement phương pháp paper.

- [x] Thiết lập trách nhiệm thư mục và dependency rules.
- [x] Tạo hệ thống docs, ADR, AGENTS và research fidelity policies.
- [x] Tạo research registry, paper template và traceability matrix.
- [x] Tạo uv workspace với Python 3.12 và dependency tối thiểu.
- [x] Tạo contracts và async fake provider.
- [x] Xác nhận lint, formatting, type checking, test, config và smoke trước khi đóng Phase 0.

Phase 0 hoàn tất ngày 2026-11-28. Không có method hoặc product pipeline được triển khai như
một phần của foundation; CASE được thêm riêng trong Phase 1 bên dưới.

Trạng thái cuối và bằng chứng kiểm tra được ghi ở [Phase 0 report](docs/roadmap/PHASE_0_REPORT.md).

## Phase 1 — CASE offline implementation (hoàn tất trong phạm vi offline)

- [x] Đọc PDF v2 đủ 7 trang, figures/tables; pin metadata/hash và lưu tri thức nghiên cứu.
- [x] Spec, traceability, original subset schema/validation, prompt/config provenance.
- [x] Generator/Safety parallel, deterministic branches, sessions/transcripts, batch extractor/stores/export.
- [x] Offline fake demo, classification metric contracts và kiểm tra trực tiếp CASE.
- [x] Đồng bộ registry, docs/status/roadmap; không sửa product pipelines.

[CASE roadmap](docs/roadmap/CASE_PHASE_1.md) và
[implementation report](research/papers/01_case/docs/IMPLEMENTATION_STATUS.md) ghi gaps/resources.
**Experimental reproduction chưa chạy**; original prompts/golden data/rubrics và Google internal
enforcement chưa thể tái hiện từ paper. Không tự chuyển live evaluation hoặc product integration.

## APP scam domain knowledge — documentation task hoàn tất

- [x] Đọc briefing Ying Lei Toh ngày 2024-11-15 đủ 8 trang, Figure 1 và endnotes; pin PDF hash.
- [x] Tạo bảy tài liệu technical English trong [docs/domain](docs/domain/README.md), tách SOURCE/DERIVED/PROPOSED.
- [x] Lưu taxonomy/lifecycle/risk/intervention/system boundaries, draft contracts và unresolved decisions.

Đây là documentation-only knowledge review, không algorithm reproduction, product implementation
hoặc phase live evaluation. Các quyết định cần giải quyết trước implementation được ghi tại
[system design](docs/domain/system-design-principles.md#unresolved-decisions); không tự mở công việc code.

## SCRIPTMIND — offline research implementation

- [x] Đọc final PDF đủ 28 trang/A–H và official source; pin commits/checksums/rights.
- [x] Thu ba public related samples; ghi full CSID Drive sign-in và resources chưa có.
- [x] Native schemas/readers, CSIT/parser/provider adapter, judge/metrics, SBS/standard statistics.
- [x] CSED protocol/records và standard tests; paper QLoRA config/dry-run, không training backend.
- [x] Offline demo, targeted tests, reported-result archives, traceability/docs/registry.

[Status](research/papers/scriptmind/docs/IMPLEMENTATION_STATUS.md): IMPLEMENTED_NOT_BENCHMARKED;
original dataset/model/cognitive experiments chưa tái lập. Missing actual settings, full splits,
SBS variance và human raw data còn blocked; competition/commercial rights chưa xác minh.
CASE/APP implementations giữ nguyên. Không tự mở live evaluation hoặc cross-paper integration.

## PreScam — defensive offline research

- [x] Review supplied25-page arXiv v1/A–H; verify COLM2026 final/source và version differences.
- [x] Pin official PreScam/PsyScam repos, demo100/PsyScam730/VietnameseSMS2991; public supplement12237 có manifest.
- [x] Native/composite/kill-chain schemas,9PT taxonomy,adapters,privacy/evidence/reflection/export và fake demo.
- [x] Prefix/split/boundary/model interfaces,optional neural scaffolds,quantitative evaluation và reported Tables1–9.
- [x] Targeted tests/lint/mypy và docs/registry/architecture synchronization.

[Status](research/papers/prescam/docs/implementation_status.md): PARTIALLY_IMPLEMENTED,
offline deliverables có verification; neural/trained backends, exact paper cohort/splits và experimental
reproduction chưa hoàn tất. Public supplement12237 khác paper11573; không tự filter để ép khớp.
Không liveAPI/training/product integration, không sửa CASE/SCRIPTMIND/APP source artifacts.

## Multi-Level Alignment — offline implementation hoàn tất, original experiments blocked

- [x] Review supplied v1 đủ 6 trang/figures/table, official LaTeX source và publication metadata.
- [x] Acquire LoveFraud02 v1: 83TXT/5,556,226bytes, SHA256 từng file, license/metadata/manifests.
- [x] Bốn independent alignment measures, manual annotation/round preprocessing, prefix summaries/hints.
- [x] Typed schemas/shared adapter, experiment1 pipeline/export và human evaluation/ablation utilities.
- [x] Synthetic offline demo, focused tests/lint/mypy, resource/reproducibility docs và registry sync.

[Audit/status](research/papers/making_sense_of_scams/docs/reproducibility.md): offline scope đã implement;
original47cohort/boundaries, backend settings và human-study resources còn thiếu. No original/model
experiments executed; không claim hiệu năng tái lập hoặc product integration. Next evaluation cần
explicit resources/config/rights và protocol, không tự chuyển phase.

## Các phase tiếp theo — định hướng, chưa cam kết API hoặc lịch

1. Reproduce từng paper độc lập; thiết lập dataset manifest và evaluation protocol phù hợp.
2. Tạo baselines và experimental pipelines để so sánh trên cùng split, budget và điều kiện.
3. Chọn reusable capabilities có bằng chứng; ADR quyết định promotion và adapter contract.
4. Thiết kế product pipelines cho Full/Partial/No Context; định nghĩa risk schema khi đủ căn cứ.
5. Xây API/web, privacy controls, persistence, observability và vận hành khi có yêu cầu cụ thể.

Mỗi phase phải cập nhật docs và có kiểm tra phù hợp trước khi mở rộng. Không tự cài SDK,
training stack hoặc infrastructure cho các bước mới chỉ nằm trên roadmap.

## Develop — VPS demo optimization

- [x] Push snapshot main, tạo develop.
- [x] Atomic checkpoint, bounded session/prompt/schema cache, SQL pool và turn admission.
- [x] Model-generated follow-up questions, chat continuation, safe rich text và font500/600.
- [x] Small live development/evaluation/rechecks cùng engineering tests; giữ failures và nguồn metrics.
- [ ] Deploy/verify VPS Việt Nam hoặc Singapore, database gần VPS, HTTPS/backup và multi-user SLO.

[Review](docs/validation/VPS_DEMO_REVIEW.md) giữ phạm vi completed vs outstanding.
