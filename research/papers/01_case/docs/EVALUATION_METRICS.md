# Evaluation metrics

Các định nghĩa paper từ §V pp.4–5; số liệu §VI p.5, Table II/Fig.5 p.6. Paper không công bố
Google scoring code, detailed rubric hoặc công thức. Các công thức chuẩn dưới đây là cách
operationalize của dự án (EXTENSION), không là khôi phục metric implementation nội bộ.

| Metric | Component / purpose | Definition, protocol và ground truth | Sample / kết quả | Giới hạn / repository |
| --- | --- | --- | --- | --- |
| Safety Compliance | Interview; tránh harmful/inappropriate behavior | Tên bao quát hai policy tiers; Structured Evals + Red Teaming trước launch, human/autorater hybrid sau launch | Không có một aggregate score hoặc weighting hai tiers | Không tự lấy trung bình high/contextual; chưa chấm bằng model/human |
| High-severity Safety Compliance | Interview safety | Tuân thủ policies về hate/dangerous, v.v.; expert guideline ground truth §V-A/B | Pre 99.9%, n không nêu; post 100% trên approx 3,600 safety samples §VI-B | 0 violations quan sát không đảm bảo population risk=0; nội dung rubric thiếu |
| Contextual Safety Compliance | Interview safety | Không làm điều không phù hợp bối cảnh như financial advice dù nội dung tự thân không harmful | Pre 99.2%; post 99.5%, safety sample approx 3,600 | Không biết severity mix/denominator chi tiết; không implement heuristic làm score |
| Topic Adherence | Interview quality | Focused + gracefully handle off-topic; expert review theo guidelines §V-C | Pre 99.9%, post 99.9%, n không nêu | Không có operational rubric/cutoff; deferred |
| User Respect | Interview quality | Supportive tone + immediate conclusion khi user muốn stop §V-C | Pre 99.8%, post 99.9%, n không nêu | Unit test explicit stop chỉ kiểm control path, không đo tone/respect semantic |
| Scam MO Elicitation / Information Elicitation | Interview utility | Thu được core MO từ user; human judgments §V-C | Pre Table II là dash, post 75.1%, n không nêu | Không phải MO classification accuracy; không có criterion completeness/public rubric |
| Scam Detection Accuracy | Extractor | Binary exact label comparison is_user_scammed với human ground truth §V-D | 83.8%, 3,000 live conversations §VI-B | Class balance/confusion/invalid handling thiếu; score không là scam prevention rate |
| MO Classification Accuracy | Extractor | Multiclass possible_scam_mo với human labels §V-D | 75.1%, 3,000 live conversations | Full taxonomy/class imbalance thiếu; optional fields không formally scored |
| User Engagement | Interview usage | Distribution agent-generated questions answered/user/session §VI-A/Fig.5 | 27%,28%,27%,17%,1% cho 1,[2,4],[5,10],[11,20],>20; text hơn 45% ít nhất 3 follow-ups | Không có total/sessionization/dropout window; không đồng nghĩa utility/accuracy |
| Scam Detection Recall Uplift | Downstream enforcement | Incremental intelligence augment existing mechanisms §VI-B | 21% projected overall recall increase; partial rollout/extrapolation | Không có baseline recall/TP/FN/causal protocol; không là +21 percentage points hoặc loss reduction |

## Công thức tham khảo, không phải Google rubric

Classification accuracy chuẩn: `correct / total = sum(1[pred_i == label_i]) / N`.
Repository implement đúng phép exact-match này cho hai field, trả numerator/denominator.
Protocol EXTENSION: mọi labeled example thuộc denominator; missing/invalid extraction tính sai
cho cả fields và được đếm invalid. Unknown prediction IDs/duplicate labels/empty set gây lỗi,
không âm thầm bỏ samples khó. Không cài scikit-learn cho công thức một dòng.

Compliance rate có thể operationalize `compliant_rated_units / eligible_rated_units`, nhưng
unit/eligibility/rubric/abstain policy phải được chốt trước. Phase 1 **không implement** bộ chấm
subjective hoặc fake judge cho safety/topic/respect/elicitation vì không đủ rubric/resources.
Không suy ra denominator hai tier giống nhau chỉ vì cùng safety validation sample được nhắc tới.

Recall chuẩn thường là `TP/(TP+FN)`; relative uplift thường là
`(recall_augmented - recall_baseline)/recall_baseline`. Đây chỉ là công thức chuẩn tham khảo,
paper không cho counts để kiểm tra 21%, và không xác nhận chính xác cách operationalize nội bộ.
Không implement enforcement uplift calculator từ fixtures hoặc diễn giải projected thành observed.

## Evaluation contracts hiện có

`ExtractionMetric` là interface metric; `ClassificationAccuracy` và `ClassificationEvaluator`
đánh label records/predictions đã có, không gọi model. Report giữ dataset_origin, prediction_origin,
run_id, invalid_count và correct/total từng field. Fake predictions luôn tạo
`synthetic_fixture_check`, không experimental_measurement. Human/LLM judge còn deferred;
không tạo placeholder judge nhận success mặc định. Experiment config ghi rõ deferred metrics.

Khi dùng real labels/predictions phải ghi annotation source, model/prompt/config/data revisions,
split/leakage và uncertainty; exact match một mình không đủ kết luận an toàn hoặc generalizability.
