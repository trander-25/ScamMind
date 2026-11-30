# Cognitive refocus additions — 2026-11-30

Product adaptation EXTENSION trong prompts/joint.md v2, entry.py, policy.py, interventions.py
và knowledge/interventions.json. Source/citation/access scope,10 strategies và9 proposed metrics:
[Cognitive defense evaluation](COGNITIVE_DEFENSE_EVALUATION.md). Mental States và APP CTA được đọc
trong phạm vi primary indexed excerpts/abstract; ScamPilot abstract/structure; SMS warnings DOI
mới xác minh bibliography, chưa full-text method/results. Không claim reproduction/effectiveness.
No new benchmark/human study hoặc research package; các mappings cũ bên dưới giữ giới hạn cũ.


# Research integration matrix

Các implementation sản phẩm và prompt đều là EXTENSION. Các source claim EXPLICIT có locator
trong research package hoặc upstream. UNDISCLOSED prompts/model internals không được tự điền.

| Nguồn và locator | Phương pháp gốc | Product adaptation, file | Verification và giới hạn |
| --- | --- | --- | --- |
| CASE System Architecture/Information Extractor | Interview và asynchronous extraction | engine.py, prompts/intelligence.md, prompts/conversational.md, per-turn extraction | Offline orchestration; không tái hiện Google production |
| SCRIPTMIND CSIT | Crime script inference, fine-tuned method | Intelligence.crime_script_status/hypothesis và prompt | Prompt-based qualitative, chưa live validated |
| PreScam prediction task | Early conversation progression | progression_status/hypothesis | Không calibrated probability, insufficient_context supported |
| Alignment methodology/hints | Bốn alignment metrics và cognitive hints | qualitative_conversation_assessment, reflective question prompt | Product không chạy original alignment metrics |
| APP Measures pp.4–6 | Pre-payment verification/intervention | policy.py, verification guidance | Versioned project rules, không attribution score weights |
| FraudRecon docs/ARCHITECTURE.md, eval_tasks.yaml | T1–T5 task decomposition | structured Intelligence/Finding | T5 là evidence links, không judge reasoning benchmark |
| FraudRecon signal_rules.txt | Fine-grained signal definitions | knowledge/research.json partial mapping | Many-to-one mapping ghi rõ mất subtype |

FraudRecon source https://github.com/Henryhe09/FraudRecon commit
`2a7ce10509784661fa1f48a73c4761a7b77192b0`, truy cập 2026-11-29.
Đã đọc README, architecture, task config, category/phase prompts và signal rules. Upstream có
24 fraud/service categories cùng `其他`; fraud phases initial_contact, trust_building, inducement,
operation_guidance, fund_transfer, sustained_pressure_discovery; benign opening, core_service,
closure. Product chưa chuẩn hóa toàn bộ taxonomy này. Danh sách categories hiện cho phép nhãn
qualitative tự do trong output và cần taxonomy governance trước public use.

Không phát hành upstream code/prompt/data do thiếu license rõ ràng. Product prompt viết riêng.
Không benchmark, dialogue reconstruction, training hoặc fine-tuning. Metadata nguồn sản phẩm
nằm tại knowledge/research.json, original results vẫn nằm riêng trong research packages.
