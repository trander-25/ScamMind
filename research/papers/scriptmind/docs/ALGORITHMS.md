# Algorithms và statistical assumptions

## Strict output normalization — REPRODUCTION

Raw text → unwrap optional code fence → parse single JSON object → normalize explicit label
aliases → Prediction validation. JSON malformed, duplicate keys, nonstandard NaN, multiple objects,
unknown label và cross-field failure đều để invalid. Không dùng substring/regex đoán negative.
Native text/parsed object/transformations phân biệt được; raw hidden/excluded ở ParseOutcome nhưng
parsed có thể vẫn nhạy cảm, chỉ lưu private khi cần. Đây khác upstream loose fallback có chủ đích.

## Case sequences và transitions — Appendix B/C

Theo case_id, sort position; reject duplicate position/unknown intent/scenario mismatch.
Observed count O(i, j) là số lần intent i được theo ngay bởi j **trong cùng case**. Không nối
case này với case khác. Vị trí không cần liên tiếp vì selected utterances có thể bỏ dòng,
nhưng caller phải xác nhận chronology/alignment gốc.

Paper Eq1 (p.24): `SR=(Observed−Predicted)/SD(prediction error)`.
`standardized_residual(O, E, sd)` implement chính biểu thức với sd caller cung cấp, nonnegative
finite O/E và sd>0. Không thể tái tính exact published SR thiếu estimator E/SD và original SBS.

`independence_transition_report` dùng **INFERRED / REPRODUCTION ASSUMPTION**:
`E(i, j)=outgoing(i)×incoming(j)/N`; denominator `sqrt(E(i, j))` là Pearson residual theo independence.
Báo cả observed-zero cells trong outgoing×incoming support. Method tag ghi rõ không paper-exact.
Không dùng threshold SR2/20 để khẳng định significance khi estimator/assumptions chưa kiểm.

## Agreement và association — standard implementations

Cohen’s Kappa: `κ=(p_o−p_e)/(1−p_e)`, p_o paired agreement, p_e tổng tích marginal proportions.
Reject unequal/empty vectors hoặc p_e=1. Pearson r là centered cross-product chia tích centered
norms; equal finite vector lengths, reject constant vectors. Kappa .91 và correlations .782–.850
là reported values, không outputs từ các hàm local trên dữ liệu tác giả. Pearson correlation
không phải agreement tuyệt đối/calibration; two-rater agreement không chứng minh taxonomy đầy đủ.

## Inferential tests — optional SciPy

independent_t_test dùng scipy.stats.ttest_ind; caller chọn Student(equal_var=True) hoặc Welch.
Báo t, df, p và pooled-SD Cohen d = difference of means / pooled SD; với Welch đây vẫn là pooled-d,
không giả là Welch-specific effect size. one_way_anova dùng scipy.stats.f_oneway, eta²=SS_between/SS_total.
Finite ≥2 values/group, không zero/undefined variance. Không auto multiple-comparison correction.

Repeated-measures/mixed helper implement balanced complete 5-stage design: subject means,
stage means, group×stage cells; SS_error=Σ(y−subject_mean−group_stage_mean+group_mean)²,
df_error=(N−G)(K−1). Stage SS=NΣ(stage_mean−grand_mean)²; interaction SS=Σn_g(cell−group−stage+grand)²;
F=(SS_effect/df_effect)/(SS_error/df_error), partial eta²=SS_effect/(SS_effect+SS_error).
P-value lấy SciPy F survival. Chỉ stage và stage×group, không between-group main effect.
Không Greenhouse–Geisser, sphericity diagnostic, bootstrap hoặc Tukey. Gọi là standard balanced
uncorrected ANOVA, không exact paper reproduction. Reject missing stages, preliminary cohort,
unbalanced groups hoặc residual variance≈0. Hand-check test có F(4,8)=11 từ SS26.4/4.8.

Nguồn triển khai tiêu chuẩn: [SciPy ttest_ind](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html),
[f_oneway](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html).
Không dùng statsmodels AnovaRM để ngầm nhận mixed factors/GG vì API không cung cấp đầy đủ.
