# Proposed integration với ScamMind

Tất cả cross-paper flows dưới đây là **EXTENSION / proposed**, không kiến trúc được papers kiểm
chứng hoặc implementation sản phẩm. PreScam không import CASE/SCRIPTMIND implementation.
Shared Conversation/EvidenceReference/ModelRequest/LLMProvider được tái dùng, không public risk
contract hoặc payment policy mới trong shared packages.

```mermaid
flowchart LR
  CASE[CASE report/context acquisition] -. proposed adapter .-> Context[Versioned shared observation boundary]
  Context -.-> PC[PreScam stage/PT/proximity research]
  Context -.-> SM[SCRIPTMIND contextual explanation research]
  PC -.-> Verify[Evidence and uncertainty review]
  SM -.-> Verify
  APP[APP payment-domain requirements] -.-> Protect[Intervention research]
  Verify -.-> Protect
```

## Schema/data mapping và losses

CASE interview là retrospective user report, không automatic live scam transcript. Nếu chuyển sang
ScamReport phải giữ source IDs, consent, chronology/missingness và không coi assistant interview
questions là scammer actions. CASE MO schema khác PreScam PT/stages; mapping cần version và loss
notes, không ép mọi CASE output có kill chain. SCRIPTMIND Korean crime-script intents cũng khác
PreScam psychological labels; không map1:1 chỉ vì cùng có từ “intent”.

Native→composite adapter hiện có ghi scam_type→scam_category, description→original_narrative;
shared_context nhận Conversation nhưng không suy tâm lý người dùng. DefensiveForecast chỉ hypotheses,
evidence refs, bounded recommendation IDs và verification requirement. Nó không giống calibrated
transaction-risk score hoặc payment authorization. Evidence refs cần resolve trên đúng observation,
không chuyển offsets giữa raw/redacted/transcript text mà không mapping.

## Full/Partial/Missing Context

| Context | Có thể tái dùng | Điều kiện/rủi ro và phần cần thêm |
| --- | --- | --- |
| Full |Evidence extraction, stage/PT representation, termination research |Consent/rights, working transcript provenance, domain calibration; no benign screening claim |
| Partial |Prefix interface, missingness/abstention, boundary research |Không fill missing turns; truncated histories có thể làm score lệch; need uncertainty/error analysis |
| Missing |Empty-context detection/context acquisition boundary |No scam/PT forced labels; neutral clarification do product policy riêng; no psychology inferred from transaction metadata |

## Trước thanh toán khác reporting intelligence

APP fast-payment context có giới hạn thời gian và loss irreversibility; late alert có thể vô ích dù
benchmark ranking cao. Termination không luôn đồng thời payment request; author AT không đo tiền
được bảo vệ. Cần timestamped case observations và separate intervention policies trước promote.
Không áp threshold.9 hoặc AT-test threshold vào MoMo khi chưa calibration/benign false-alarm study.

Reusable candidates:read-only ingestion/manifests, evidence references, audit, strict contracts,
prefix leakage controls, boundary selector, metrics và abstention. Chúng vẫn paper-local; chỉ trích
capability khi có consumer/interface ổn định, evaluation/rights và ADR promotion. No cross-paper
orchestration/product API/monitoring/transaction enforcement trong nhiệm vụ này.
