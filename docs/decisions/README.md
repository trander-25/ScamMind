# decisions

[ADR-0015](0015-cognitive-defense-partner-boundary.md): refocus B2B2C, zero-LLM entry,
partner-owned controls, grounded CognitiveContext và policy v2. Runtime acceptance pending.

- **Mục đích:** Lưu Architecture Decision Records.
- **Phạm vi:** ADR-0001 đến 0008 accepted; 0000 là template. 0005 ghi CASE;
  [0006](0006-scriptmind-offline-research.md) ghi SCRIPTMIND offline/rights/adapter/statistical assumptions.
  [0007](0007-prescam-defensive-offline-reproduction.md) ghi PreScam versioning/cohort/privacy/defensive adaptation.
  [0008](0008-multi-level-alignment-offline.md) ghi alignment formulas/data/unknown settings và offline scope.
- **Được đặt:** Context, Decision, Alternatives, Rationale, Consequences và Status.
- **Không đặt:** Nhật ký chat, TODO nhỏ hoặc sửa lịch sử decision âm thầm.
- **Phụ thuộc:** Link evidence, architecture docs và ADR superseding.
- **Mở rộng:** Tạo ADR đánh số tiếp, ghi ngày/status; supersede bằng ADR mới. Đọc 0001 về layers, 0002 về uv, 0003 về contracts/provider, 0004 về fidelity/promotion.

Product decisions hiện tại gồm [ADR-0009](0009-scammind-product-mvp.md) và
[ADR-0010](0010-product-runtime-hardening.md), theo master prompt và yêu cầu native runtime review.

[ADR-0011](0011-public-demo-sandbox.md) mở Sandbox công khai với rate limits dùng chung và
owner token theo từng phiên.

[ADR-0012](0012-interactive-background-persistence.md) bổ sung interactive tasks một worker,
202/polling, cache có giới hạn và hiển thị kết quả trước final database save.

[ADR-0013](0013-joint-streaming-long-context.md) cập nhật inference sang một joint call,
SSE text, context dài, audited output adapter và rate limit một worker trong RAM.

[ADR-0014](0014-vps-cache-and-chat-experience.md) giới hạn tài nguyên VPS, bounded cache/queue,
atomic checkpoint, prompt caching và adaptive follow-up chat; có evaluation/failure audit riêng.

