# Research insights cho ScamMind

Mỗi insight dưới đây tách bằng chứng paper khỏi EXTENSION của dự án; không phải phương pháp
đã kiểm chứng trên MoMo hoặc tiếng Việt.

| Insight / bằng chứng | Ý nghĩa và reuse | Điều kiện / rủi ro / extension |
| --- | --- | --- |
| Context và progression quan trọng (§3.1, CSIT) | Có thể tái dùng task/parser/native targets để nghiên cứu intent-aware reasoning | Cần authorized conversational context; không đồng nhất continuation đúng với fraudscore calibrated |
| Domain-specific knowledge (§3.2–3.3, Table 2) | Fine-tuning theo miền cải thiện nhiều scores; giữ benign examples để giảm over-alert | Korean prosecutor cases không đại diện Vietnam wallet scams; cần local benign/scam cases và split theo case |
| Intent rationale bổ sung binary label (G) | Judge interface đánh giá ý nghĩa, không chỉ exact tokens | Rationale plausible có thể sai;reviewed references không chứng minh evidence grounding; cần claim verifier |
| Cognitive assistance khác detection (E/H) | Đánh giá người dùng có hiểu và xác minh tốt hơn, thay vì chỉ ACC | Selected accurate predictions và police/audio cues confounded; cần wrong-model/neutral-brand conditions |
| Single warning chưa có hiệu ứng significant (Table 21, p.339) | Timing/context/intervention burden đáng nghiên cứu | Không suy mọi single warning vô ích;sample nhỏ và thiết kế cụ thể |
| Judge cần validation (Table 14) | Reuse paired score/Pearson utilities, human schemas | Correlation không calibration;judge drift/domain shift, need blind human review |
| Privacy ảnh hưởng deployment (A/F) | Provider injection hỗ trợ future local/secure execution | Package hiện chỉ fake, không on-device performance/privacy certification |
| Benign context là bài toán riêng (Table 7) | GroundTruth và Prediction validators khác nhau; không bỏ benign rationale | No context phải abstain/request context, không non_scam by default |

## Full Context

Conversation đầy đủ có thể đi vào shared Conversation→CSIT adapter, giữ chronology/source refs.
Reuse native-reader/parser/evaluation. Still missing payments/account context, domain calibration,
safe intervention policy. Authorization rõ trước dùng real dialogue. Không tự truyền CASE output
thành CSID ground truth; cần mapping và đánh giá semantic loss riêng.

## Partial Context

CSID dùng partial context nên phù hợp nghiên cứu early understanding, nhưng không bảo đảm mọi
fragment đều đủ kết luận. Cần báo coverage, quality/timestamp, uncertainty và request thêm bằng chứng.
EXTENSION metrics: detection delay by stage, recall at safe intervention horizon, FP per real benign
transaction, calibration và user-comprehension. Chúng chưa phải reported metrics của SCRIPTMIND.

## Missing Context

TaskInput hiện reject empty conversation. Không biến thiếu dữ liệu thành label benign/risk low.
Future fallback có thể thu contextual signals với consent hoặc hướng dẫn verification chung;
đó là product policy cần ADR/evaluation, không suy từ model CSIT. Không cố reconstruct hội thoại
riêng tư từ payment metadata hoặc dùng synthetic continuation thay observation.

## Research gaps có thể theo đuổi sau

Vietnamese code-switching/call-chat/payment handoff, verified impersonation labels, early-stage
assessment dưới missingness, misleading rationale và context injection, localized intervention
comprehension, financial-harm/time-to-verification và alarm fatigue. Mọi metric mới phải đánh
EXTENSION, baseline/dataset/human protocol rõ, không tự gắn thành original results hoặc live evaluation.
