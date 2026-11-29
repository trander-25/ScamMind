# Technical evaluation

ORIGINAL_PAPER §4/Table 2 p.16, Appendix G pp.33–35, Table 14–17. Original code không có đầy đủ
classification metric implementation hoặc sample manifest; FP/FN denominator chưa đủ căn cứ.
Local metrics là standard definitions với policy explicit, không tuyên bố giống exact tác giả.

| Metric | Definition local | Ground truth / protocol / limitation |
| --- | --- | --- |
| accuracy_all_labeled |(TP+TN)/N labeled | Invalid/missing penalized, không guessed label |
| accuracy_valid_only |(TP+TN)/N valid | Report cùng invalid count, không che parse failures |
| precision_valid_only |TP/(TP+FP)|Positive=scam;undefined denominator→null |
| recall_valid_only |TP/(TP+FN)|Chỉ outputs valid;không coi missing là FN gốc |
| f1_valid_only |2TP/(2TP+FP+FN)|Null khi undefined;không weighted/macro F1 giả định |
| fp/fn_proportion_all_labeled |FP/N, FN/N|Tách khỏi class-conditional rates |
| false_positive_rate_valid_negatives |FP/(FP+TN)|Mẫu valid negative labels |
| false_negative_rate_valid_positives |FN/(TP+FN)|Mẫu valid positive labels |
| fp/fn_fraction_all_class_labels |FP/N_negative, FN/N_positive|Đồng thời báo coverage/invalid, không diễn giải rate này đủ xử lý missing |
| parsing_failure_rate |invalid/N | Unknown/malformed/missing remain unclassified |
| Next Utterance semantic score |Mean finite0–1 judgments | Reference continuation, Table 15;no exact match rubric invented |
| Intent Inference semantic score |Mean finite0–1 judgments on rationale | Not intent-ID classification accuracy |
| Pearson judge/human |Paired score association | Human semantic1–7, LLM0–1;different scale, not calibration |

Saved predictions phải object keyed sample_id; extra IDs/duplicate GT IDs/empty GT reject,
missing prediction báo invalid. Source CSV bỏ conv_id không được join theo thứ tự khi chưa audit.
Schema/parsing transformations giữ separate from raw; không substring label inference.

`SemanticJudge` protocol và `ProviderJudge` dùng shared LLMProvider; parse scalar đơn,
noNaN/inf/out-of-range. Mock dùng FakeLLMProvider với fixed scores, không tương đương meaningful
LLM-as-a-Judge. aggregate_scores reject duplicate(sample, field) và mixed mock/saved origins.
HumanRating dùng anonymous rater_id, score1–7; chưa có recruitment/rating UI hoặc real human data.

Paper human validation dùng 200 ZS và200 FT samples, two experts; correlation.782–.850, p<.001
(Table 14). Sampling seed/exactitems/rawratings/judge version của run chưa đủ. Source judge
gpt-4o-mini, temp0, max10 khác baselineGPT4o; local prompts paraphrase, không exact original scoring.
Không claim test fixtures kiểm chứng scientific validity hoặc pretrained model quality.

```powershell
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli evaluate-saved --truth PATH_TO_AUTHORIZED_TASK_SA_TEST --predictions PATH_TO_ID_KEYED_PREDICTIONS
```

Lệnh không gọi LLM; kết quả input provenance phải audit riêng, không tự thành REPRODUCED_LOCALLY.
Không print raw context. Report schema và evaluation.yaml lưu denominator/result-origin policy.
Đối chiếu archived paper results giữ `REPORTED_BY_AUTHORS`,`locally_reproduced:false`.

Live evaluation sau này cần authorization, license, data split/leakage audit, immutable models+params,
output schema/invalid policy, budget, judge calibration/human sample, privacy and run manifest. Không
gửi samples cho commercial API hoặc chạy benchmark trong nhiệm vụ này.
