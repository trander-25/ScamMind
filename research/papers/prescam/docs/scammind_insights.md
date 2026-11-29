# Research insights và câu hỏi tiếp theo

| Insight được paper hỗ trợ | Ý nghĩa kỹ thuật / reuse | Điều kiện, limits và EXTENSION |
| --- | --- | --- |
| Contextual content tốt hơn position prior cho nhiều encoders (Table 1) |Position-only baseline kiểm structural shortcuts |Split by case, balanced vs sparse prefix regimes cần tách; no proof of real scam recognition |
| Highest AT khác highest ROC/AP (Table 1) |Ranking, operating point và timely warnings là mục tiêu khác |Report firing coverage/false alarms; đo warning trước payment riêng |
| Limited có similarity cao nhưng action hit thấp (Table 2) |Lexical plausibility không đủ semantic progression |Cần faithful grounding/temporal metrics, không optimize ROUGE để gọi model safer |
| Multi-label PT/stages có ích cho representation (§3/F) |Giữ technique, observed quote và inferred summary riêng |PT không proof of scam; benign context phải được đánh giá, không forced label |
| Reflection QC tăng mean nhỏ, reviewers khác nhau (Tables5–6) |Audit/reject/fallback có giá trị hơn assume rewrite improved |Original source là truth; semantic verification/human calibration còn thiếu |
| Judge agreement cao nhưng vẫn có lỗi (Tables7–8) |Validate direction, granularity, case-level disagreements |.920agreement không guarantee local/domain-transfer accuracy; no fake scientific judge |
| Benchmark xuất phát retrospective narratives (§4/B/C) |Source metadata/quality flags quan trọng |Incomplete/biased timeline, not live conversation; need new consented timestamped evaluation |

## Full Context

Reuse observed evidence extraction, kill-chain visualization/research và score adapters; test model
có dùng future summary/outcome leak không. Trước sản phẩm cần verify timeline, semantic attribution,
user comprehension và privacy/latency. Không claim same score đo nguy cơ mất tiền.

## Partial Context

Không suy những lượt vắng mặt. Đo uncertainty/abstention và effect của prefix truncation; boundary
likelihood là readiness signal, không justification cho kết luận chắc chắn. Hướng nghiên cứu mới:
coverage vs detection delay, grounded hypotheses, calibration theo available context và thời gian
còn lại trước giao dịch. Các metrics này là EXTENSION, không original author results.

## Missing Context

Empty observation phải insufficient_context hoặc request_context. Transaction amount/payee/time
không đủ suy người dùng đang sợ hãi, thích ai hoặc chịu technique cụ thể. Neutral clarifying
questions có thể thu evidence với consent nhưng cần product design/evaluation riêng.

## Việt Nam và thanh toán số

Vietnamese SMS related dataset có legitimate negatives hữu ích cho false-alarm research, nhưng
label 1 gộp spam/scam và chỉ một message. Không chuyển thành scam stages/termination GT hoặc coi
reported author PII masking thay human review. Cần legitimate transaction contexts, multi-turn
Vietnamese/code-switching datasets, timestamped intervention windows và measured protection
outcomes. TeleAntiFraud gợi multimodal research nhưng language/synthetic provenance/task khác.

Priorities sau này:resolve official cohort mismatch, case/time split validation, judge semantic/temporal
calibration, benign transfer, adversarial context handling, privacy-preserving data collection và
decision-quality evaluation. Không tự chạy acquisition rộng/training/live evaluation chỉ vì có scaffold.
