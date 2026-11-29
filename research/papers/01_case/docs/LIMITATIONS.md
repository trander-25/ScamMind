# Limitations và assumptions

## Tác giả thừa nhận — §VII-C p.7

1. Chỉ evaluate English conversations; multilingual model không tự chứng minh multilingual
   system correctness. Tiếng Việt trong docs không có nghĩa implementation đã được evaluate tiếng Việt.
2. Prompt engineering linh hoạt nhưng có thể kém robust hơn fine-tuned model cho một số nuance;
   không có ablation số liệu để định lượng trong paper.
3. Human reviewers vẫn cần lâu dài để validate/calibrate autoraters, tránh degradation.

## Tài nguyên/chi tiết thiếu trong paper được cung cấp

Original prompts/examples, exact termination token/canned messages/safety output labels,
decision precedence, schema đầy đủ/enums/word limit, model API revisions/decoding params,
golden dataset và split, expert rubrics, autorater implementation, risk/enforcement algorithms.
Không nhận rằng tất cả tài nguyên này không tồn tại ở mọi nơi; PDF không cung cấp đủ để reproduce.
Golden set unavailable trong input hiện tại, model API availability chưa assessed.

## Assumptions implementation — EXTENSION

| Lựa chọn | Lý do / consequence |
| --- | --- |
| Project prompts v0.1.0 + synthetic ICL | Chạy được offline, không khôi phục Google prompt/golden behavior |
| Marker `<CASE_END>`, fixed replies, safety verdict labels | Actual strings/output protocol không công bố; Fig.3 placeholder không đủ chứng minh literal production |
| Stop API signal, max 12 user turns, branch precedence và fail-closed | Control path có thể test; không một natural-language stop detector hoặc policy original |
| In-memory, per-instance locks, batch 8 explicit pump | Không durable, distributed, exactly-once hoặc scheduled batch reliability |
| Open categorical strings, strict bool/frozen/extra-forbid, nullable optional nội bộ | Tôn trọng incomplete catalog; không tương thích trực tiếp full internal schema nếu có extra fields |
| Word cap null; optional whitespace count nếu cấu hình | Không gán word limit/tokenization riêng thành Google parameter |
| Missing/invalid prediction sai trên toàn denominator | Minh bạch failure, không biết Google dùng cùng convention hay không |

## Giới hạn code hiện tại

Fake trả text cố định, không có safety understanding, scam reasoning, Gemini safeguards hoặc
vendor parity. Không output moderator độc lập; Generator prompt là một layer cần evaluation.
Không real API/PII redactor/retention system/auth/network retry/timeout/cost accounting.
Transcript chỉ giữ messages thực sự trao đổi, không unsafe generated candidate hoặc prompts ẩn.
Technical IDs/timestamps khác giữa runs; deterministic fixture responses không làm toàn JSON
artifact byte-identical. Cross-agent-instance/distributed concurrency chưa bảo vệ.

Chưa có held-out data, benchmarks, human raters, autorater calibration, causal impact study hoặc
product integration. Partial rollout/extrapolation của paper không chuyển thành hiệu quả repository.
Không làm payment decisions, account enforcement hoặc financial-loss claims.

## Cần kiểm chứng sau này

Natural-language stop, refusal/topic handling, unsafe false positives, prompt injection, data
minimization trong free text, incomplete evidence behavior, schema taxonomy/version mapping,
cross-domain/locale transfer, evaluation leakage và invalid-output rates với model thật.
