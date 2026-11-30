# Cognitive defense — research guidance và proposed evaluation

Ngày 2026-11-30. Product adaptation **EXTENSION**, không experimental reproduction.
Không benchmark, model judge, paid inference hoặc human study trong lượt này. Chưa có score mới.
Không lấy outcome “tạm hoãn” trong demo làm fraud prevented hoặc loss reduction.

## Bằng chứng tham khảo và giới hạn đọc

| Nguồn primary | Nội dung đã đối chiếu | Adaptation / giới hạn |
| --- | --- | --- |
| [Mental States: A Key Point in Scam Compliance and Warning Compliance in Real Life, 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9317489/) — §§2.5.2,3,4; [publisher](https://www.mdpi.com/1660-4601/19/14/8294) | Phân tích quá trình tiếp nhận warning trong hoàn cảnh scam; nghiên cứu thực địa cảnh báo có trade-off effectiveness/non-disturbance. Đã đối chiếu các đoạn được primary search index cung cấp; direct access có anti-bot. | Giải thích relevance theo lời user và hành động kiểm chứng. Không suy ra mental diagnosis, personality hoặc hiệu quả ScamMind từ nghiên cứu này. |
| [Preventing Payments Fraud in the FinTech Era: New Evidence from a Behavioural Experiment, Akesson/Gathergood/Quispe-Torreblanca, 2023-08-05](https://www.nottingham.ac.uk/cedex/documents/papers/cedex-discussion-paper-2023-08.pdf) — abstract; SSRN4532757 | Abstract primary indexed cho biết thử nghiệm hành trình thanh toán và redesigned calls-to-action, so với warnings. Direct PDF bị hạn chế; không tự điền treatment/sample/result chi tiết. | Nút pause/verify và normal fast path thay generic warning ở mọi bước. Không chuyển hiệu quả paper thành product claim. |
| [From “Be Careful” to “Here's Why”: Investigating User Reasoning with Context-Specific SMS Scam Warnings](https://doi.org/10.1109/SP63933.2026.00200), IEEE S&P2026 | [CMU CUPS bibliography](https://cups.cs.cmu.edu/) xác nhận tên/DOI và nhóm tác giả. Chưa truy cập được full text; không khẳng định đã đọc method/results/rubric. | Evidence explanation là lựa chọn của dự án; chưa attribution một thuật toán hoặc mức cải thiện cụ thể từ paper này. Cần full text để nghiên cứu tiếp. |
| [ScamPilot, arXiv2601.22426v1, 2026-01-30](https://arxiv.org/html/2601.22426v1) — abstract, component headings | Conversational simulation + quiz/advice/feedback, human study N=150; abstract mô tả action-oriented advice. | Gợi ý reflection và verification dễ thực hiện; không tạo scammer agent, training simulator, quiz study hoặc tuyên bố tái lập kết quả. |

Các nguồn trên hỗ trợ định hướng, không chứng minh policy/regex/model hiện tại chính xác.
Original code/data/prompts không được sao chép. Không tạo research package mới hoặc promote
research implementation vào runtime. Các paper offline cũ vẫn độc lập, registry không đổi.

## Intervention library thực tế

`pipelines/scammind/knowledge/interventions.json` chứa10 guidance strategies, đưa vào system
prompt cache, không vector/RAG hoặc extra selector call. Policy thực chọn context_acquisition,
cognitive_pause, independent_verification, abstention, human_escalation. Reconciliation có
grounded trust reflection hoặc consider-the-opposite framing. evidence_explanation,
perspective_taking và actionable_defense hiện là prompt guidance, chưa selector hoặc efficacy
validation độc lập. Đây không phải10 agents hoặc10 inference calls.

## Proposed protocol — chưa thực nghiệm

So sánh baseline generic warning, bản adaptive và normal no-intervention trên synthetic tasks
có annotation độc lập. Tách development/test theo conversation/person/source; không dùng hidden
story hoặc future turns làm model input. Phân tầng legitimate/scam, limited/partial/full,
partner allowed/warning/blocked, VI/EN, decline, provider failure và contradictory evidence.
Không tối ưu prompt trên test labels. Annotators ghi necessity, evidence spans và acceptable
verification actions trước khi xem output. Báo disagreement/missingness, không ép một nhãn chắc chắn.

Human study cần consent, thiết kế được duyệt, recruitment/sample-size analysis, blinded raters,
counterbalancing, pre/post items và delayed transfer task. Chưa recruitment hoặc power calculation.
Rubric bên dưới là đề xuất dự án, không rubric/công thức của Google hoặc các nguồn trên.

| Metric | Định nghĩa/protocol đề xuất | Ground truth và giới hạn |
| --- | --- | --- |
| Manipulation Awareness | Chênh lệch tỷ lệ xác định đúng cue và giải thích được lý do giữa pre/post, task mới | Human rubric độc lập; không đo bằng số từ hoặc self-report tự động |
| Safe Decision Rate | Số quyết định phù hợp task safety goal / số eligible decisions | Annotated task, phân tầng scam/legitimate; pause mọi task không coi là tốt |
| Independent Verification Rate | Số task có hành động kiểm chứng độc lập hợp lệ / số task cần kiểm chứng | Quan sát hành động trong controlled study; nói “sẽ xác minh” khác thực hiện |
| Warning Relevance | Blinded rater đánh giá cue/context-specific fit và hữu ích | Báo agreement, không lấy model tự chấm làm scientific ground truth |
| Context Acquisition Efficiency | Số material gaps được giải quyết / số câu hỏi; kèm turns-to-action | Gap annotation và transcripts; zero-question task báo N/A thay chia0 |
| Interaction Cost | Turns, questions, time-on-task, abandonment và perceived burden | Phân phối theo cohort; nhiều engagement không mặc nhiên tốt |
| Legitimate Completion Rate | Legitimate tasks hoàn tất phù hợp partner controls / eligible legitimate tasks | Synthetic legitimate label độc lập; không ép completion khi mandatory block |
| Unnecessary Intervention Rate | Intervened tasks được annotator xác định không cần / tasks không cần | Phân biệt optional screen với LLM intervention; phải report denominator |
| Evidence Grounding Quality | Valid exact span/reference claims / claims cần evidence; báo unsupported interpretation riêng | Mechanical validator chỉ provenance, không truth hoặc manipulation correctness |

Invalid/timeout/abstain giữ riêng, không loại khỏi denominator âm thầm. Báo N, error counts,
confidence intervals/variance khi đủ dữ liệu, model/prompt/policy/config versions, tokens/cost và
latency boundaries. Không chạy live judge giả. Không báo benchmark pass từ lint/build/screenshots.

## Operational telemetry đã có source

State.operational_metrics: question_count (question keys đã chấp nhận), last_turn_provider_attempts
(gateway attempts, gồm retries), logical_model_calls (completed logical calls trong timeline),
last_strategy, last_turn_seconds (checkpoint + xử lý đến trước final SQL save). Đây là số phát sinh
khi runtime chạy, chưa thu mẫu mới. Không thay cho end-to-end/first-text/persist latency hoặc cost
ledger. Completed calls không tính provider failures; dùng llm_usage/attempt count để phân tích lỗi.
Session outcome qua existing outcome field, có source demo/user-reported; không verified fraud label.
Zero-LLM/no-session fast paths không có session telemetry/aggregate SQL; chưa có dashboard/study export.
