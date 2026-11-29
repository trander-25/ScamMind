# Limitations và outstanding resources

## Giới hạn phương pháp

Primary v1 §4–7/Appendix B–D: benchmark dựa trên retrospective victim reports có missingness,
recall/selection bias, category mismatch và LLM-derived structure/labels. Không phải mọi round là
verbatim chat turn. PT/action coverage không bảo đảm sequence đúng thứ tự hoặc prediction có ích
trước thời điểm mất tiền. Limited Task2 còn được cấp gold remaining-action count.

Positive/negative Task1 là gần/chưa gần Termination trong scam-related conversations, không scam/
benign screening. Alert FPR10% trên các prefixes đó không bằng tỷ lệ cảnh báo nhầm trong thanh toán
thực tế. Test-set calibration chỉ tái hiện evaluation convention, không đủ deployment calibration.
Không số liệu nào ở đây chứng minh giảm financial losses hoặc efficacy trên MoMo/tiếng Việt.

Reflection mean improvement.27/8 không khẳng định từng output tốt hơn; human review200 cases, judge
validation100 cases/199 actions còn thiếu raw labels, selection seeds và immutable evaluator versions.
Exact substring evidence không chứng minh summary/PT semantics hoặc timeline sự kiện thực tế.

## Resources đã có nhưng chưa đủ exact reproduction

- Public official demo100 records đã validate native schema, không original benchmark splits.
- Conference supplement có **12,237 records**, khác paper11,573. Chỉ count/metadata inspection,
  chưa full schema validation/processing. Không tự chọn bộ lọc để ép count.
- Original curated cohort, Task1 IDs/splits, Task2 train/val/test, boundary labels, trained checkpoints
  và exact run environments chưa xác minh/thu được. Không gọi public ZIP là exact paper release.
- PsyScam public D2 chỉ730 related records, không full dataset hoặc PreScam substitute. Vietnamese
  SMS có legitimate/spam-or-scam labels, không stage/PT annotations; không tạo progression GT từ chúng.
- Hai official code repos không LICENSE file; README intended-use restrictions không là grant cho
  mọi hình thức redistribution/commercial use. Competition/MoMo rights cần kiểm riêng.

## Implementation assumptions / deviations

Strict JSON, unknown/error states, source-resolved ROC-AUC, all-case failure coverage, sorted-ID split,
PsyScam name mapping, privacy review gate, evidence offsets/audit và defensive forecasting là các
local choices có traceability. Binary NO được giữ not_multi_round, không tự kết luận single-round.
Explicit interaction_hint cho single_round/insufficient_information là EXTENSION do caller cung cấp.

Native category enum lấy20names của demo; external report categories không bị ép vào enum. JSON
Schema snapshots không biểu diễn hết validators. Processing gate dựa provenance caller supplied,
không xác thực legal permission hoặc human review identity. Regex redaction bỏ sót names, addresses,
accounts và nhiều identifiers; automatically_redacted chưa đủ gửi model/export. Raw storage ignore
không tự tạo encryption, OS ACL, retention hoặc cloud-sync controls.

## Những gì chưa implement hoặc chưa kiểm chứng

Neural architecture factories và generic binary tensor training scaffold chưa runtime verified vì
Torch/Transformers không cài; preprocessing/vocabulary/sentence embeddings/backend lifecycle chưa
là complete training pipeline. BERT/RoBERTa cần local checkpoint; generic binary trainer không thay
HF supervised training wrapper. Classical fit function có code nhưng chưa chạy training.

BERTScore chỉ có saved-score contract/model provenance, không local compute; ROUGE-L optional adapter
chưa cài dependency/chạy. Human quality evaluation chỉ schema/methodology, không actual raters.
No commercial API, real LLM inference, training, full dataset processing, large benchmark, performance,
cross-paper orchestration hoặc product integration. Original generative Task2 không implement theo
chỉ thị phòng vệ; defensive_forecast là rule-based EXTENSION, không action predictor được benchmark.

## Cần làm trước live evaluation

Xác minh rights/privacy, resolve12,237vs11,573 cohort, obtain original split/label/checkpoint manifests,
pin model/prompt/decoding/runtime versions và làm rõ turn/Termination index. Kiểm data leakage,
judge calibration/invalid policy, compute budget và held-out evaluation. Nếu bổ sung validation hoặc
Vietnamese/benign corpus phải dùng extension profile, không thay paper profile rồi gọi exact result.
Không tự bắt đầu các bước tốn phí hoặc live experiments trong nhiệm vụ này.
