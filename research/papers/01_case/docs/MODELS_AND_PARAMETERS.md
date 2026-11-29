# Models and parameters

| Component | Paper model | Method và mục đích | Rationale / source |
| --- | --- | --- | --- |
| Generator / Interviewer | Gemini 2.0 Flash | Prompt-based investigative interview, không fine-tune | Speed/capability/cost §IV-B/C p.2 |
| Input Safety Filter | Gemini 2.0 Flash | Classify input policy tiers, parallel Generator | §IV-B/D pp.2–3 |
| Information Extractor | Gemini 2.0 Flash | Role/schema-guided few-shot ICL | §IV-B/E pp.2–3 |
| R&D benchmarks | Gemini 2.0 Pro | Explore upper capability bound | §IV-B p.2; không có comparison table |
| Autorater | Không nêu exact model | Evaluate transcripts theo policy/guidelines human | §V-E p.5, Fig.4 p.6 |

Không nêu training data/hyperparameters cho fine-tuning vì phương pháp chính chọn prompt
engineering; không suy ra tất cả model nền chưa fine-tune. Không nêu exact API model revision,
temperature, top-p/top-k, token budget, seed, timeout, batching interval, concurrency hoặc retry.
Không biến `Gemini 2.0 Flash` thành một API ID do dự án tự đoán; hiện chưa đánh giá model có còn
available qua API ngày nay hay không, không gọi mạng hay tự thay bằng model mới.

`configs/paper_reference.yaml` lưu tên paper model và null cho params chưa nêu, không là runnable
configuration. `configs/offline.yaml` dùng ba fake IDs riêng, prompt v0.1.0, max 12 turns và
batch size 8 do dự án chọn (EXTENSION). Temperature/max_output_tokens để null, không tự lấy
defaults foundation fake.yaml thành tham số paper. Fake không thực thi generation budgets.

Khi live evaluation: chọn adapter thực theo nhiệm vụ mới; ghi exact model/revision, resolved
decoding params, base safety settings, latency/cost/budget và deviations so với model paper.
Không dùng kết quả fake làm benchmark model. Chi tiết constraints vendor phải validate tại
adapter; shared provider interface hiện không bao trùm mọi response type/safety block.
