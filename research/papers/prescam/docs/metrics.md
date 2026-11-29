# Metrics, denominators và evaluation boundaries

Primary v1 §5/H pp.6–7,21–25, D pp.16–18; source rt_detect/metrics.py/evaluate_generation.py.
Local functions không đọc results/reported hoặc dùng author scores làm runtime outputs.

## Task1

| Metric | Local definition/protocol | Limits |
| --- | --- | --- |
| ROC-AUC |Binary rank ROC-AUC over all valid labeled prefixes, sklearn.roc_auc_score |V1 gọi area under risk trajectory; source resolves ROC, không monotonicity measure |
| AUPR |sklearn.average_precision_score, weighted precision by recall increments |Không trapezoidal PR-AUC; class prior/positive k ảnh hưởng comparison |
| AT@FPR.1 |ROC thresholds, last threshold with FPR≤.1 trên test; per-case N−first crossing index |Discrete achieved FPR có thể thấp hơn.1; test calibration không production protocol |
| AT mean |Mean **fired cases only** |Phải đọc cùng firing_rate_all_cases, n_fired, n_cases, coverage |

Không include invalid/missing score trong ROC/AP, nhưng giữ n_labeled, n_valid, invalid_count và
all-case firing denominator. Source loại các fully-invalid cases khỏi group denominator; local
giữ chúng để tránh che failure, đây là EXTENSION. One-class/no-valid data trả null ROC/AP, không
điền0.5 hoặc bỏ qua coverage. Duplicate(case, turn), conflicting horizons và nonfinite scores reject.
Threshold∞ thể hiện `threshold:null, threshold_above_all_scores:true`, không nonstandard JSON Infinity.

Formal v1 `τ=inf{τ:FPR≤α}` và continuous-risk wording cần đọc cùng finite observed thresholds trong
source. Local không gọi threshold selection độc lập khỏi held-out labels. Positive prefixes của
scam-related cases không phải actual benign conversations, FPR không là wallet false-alarm rate.

## Task2 trên saved predictions/annotations

Với mỗi case, ActionHitRate=number of covered gold action elements /number of gold elements;
PTHitRate=|goldPT∩foundPT|/|goldPT|; Precision=number of supported predicted elements/number of
predicted elements. Macro average theo case; empty denominator trả null và n_defined, không tự điền
perfect score. JudgeVerdict strict boolean vectors khớp mỗi direction; unknown/duplicate PT rejects.

Paper §5.2 dùng set formula, trong khi source H.2 judge làm one-hit-per-gold-action over full future
continuation. Đây không đơn giản exact string matching. Một supplied prediction có thể cover nhiều
gold actions; order không được kiểm. Local không tự tạo semantic equivalence oracle hoặc fake scientific
judge. ProviderActionJudge chỉ chạy injected fake trong workflow này và chỉ chấm input có sẵn.

BERTScore:source dùng roberta-large và concatenated actions; SavedBERTScore giữ externally measured
F1/model/run provenance,**local calculation chưa chạy/không download weights**. ROUGE-L optional
adapter dùng rouge-score với Porter stemming như source, dependency chưa cài/test. Không dùng một
khác tokenizer/LCS rồi gọi exact source metric. High similarity không đảm bảo action/PT correctness.

## Quality control / judge validation

HumanQualityRating có PT Accuracy, Summary Quality, Round Structure, Verbatim Accuracy, mỗi0–2,
tổng8; không metric tự động tính semantic quality. Paper report là các Table 4–8 archives.
Agreement=(matching binary judgments)/N; Kappa=(p_o−p_e)/(1−p_e), precision/recall/F1 qua sklearn.
judge_agreement ghi **original=reference, reviewer=prediction** để phù hợp orientation Table 8 counts.
Không mặc định đảo chiều rồi vẫn gọi là cùng reported precision/recall. Undefined Kappa trả null.

Sample sizes:human QC200 casess×3reviewers; judgevalidation100cases/199actions; reported agreement.920,
Kappa.774. Không có raw annotations hoặc model-version manifests đủ để replicate validation.

## Research extensions

- temporal_consistency:proportion adjacent matched reference indices strictly increasing;0/1 pair
  insufficient returns null. Input alignment cần caller xác minh, không auto infer event chronology.
- grounding_report:exact resolved source quotes /total spans; không chứng minh summary/PT semantics.
- abstention_report:decision coverage, abstention rate, accuracy conditional on decided cases; không
  coi unknown là benign. Đọc coverage cùng conditional accuracy để tránh selective reporting.

Các metrics này gắn EXTENSION, không original PreScam scores. Tests dùng tiny neutral labels/vectors,
không detections từ real model. Saved benchmarks tương lai cần input/run provenance, không chỉ metric JSON.
