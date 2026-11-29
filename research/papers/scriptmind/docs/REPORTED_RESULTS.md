# Reported results — không phải local reproduction

Tất cả files trong `results/reported` có `result_status: REPORTED_BY_AUTHORS`,
`locally_reproduced: false`, source table/printed page/PDF page. Số dưới đây giữ rounding
của paper, không computed từ dữ liệu local. Nguồn final EACL2026, pp.11–38.

## Table 2 — p.16

| Model | Method | ACC | F1 | FP/FN | Next utterance | Intent inference |
| --- | --- | --- | --- | --- | --- | --- |
| Llama-3.2-1B-Instruct | ZS | 0.55 | 0.56 | 0.24/0.21 | 0.04 | 0.17 |
| Llama-3.2-1B-Instruct | ScriptMind -FT | 0.91 | 0.92 | 0.06/0.02 | 0.39 | 0.57 |
| EXAONE-3.5-2.4B-Instruct | ZS | 0.58 | 0.65 | 0.31/0.11 | 0.30 | 0.51 |
| EXAONE-3.5-2.4B-Instruct | ScriptMind -FT | 0.94 | 0.94 | 0.06/ 0.01 | 0.53 | 0.73 |
| Midm-2.0-Mini-Instruct | ZS | 0.48 | 0.44 | 0.23/0.29 | 0.11 | 0.29 |
| Midm-2.0-Mini-Instruct | ScriptMind -FT | 0.74 | 0.67 | 0.03/0.23 | 0.33 | 0.53 |
| Llama-3.1-8B-Instruct | ZS | 0.50 | 0.67 | 0.50/ 0.00 | 0.19 | 0.54 |
| Llama-3.1-8B-Instruct | ScriptMind -FT | 0.80 | 0.76 | 0.01/0.19 | 0.41 | 0.54 |
| SOLAR-10.7B-Instruct | ZS | 0.64 | 0.72 | 0.33/0.03 | 0.16 | 0.44 |
| SOLAR-10.7B-Instruct | ScriptMind -FT | 0.85 | 0.82 | 0.00 /0.15 | 0.44 | 0.50 |
| EEVE-Korean-Instruct-10.8B | ZS | 0.71 | 0.74 | 0.21/0.09 | 0.42 | 0.52 |
| EEVE-Korean-Instruct-10.8B | ScriptMind -FT | 0.98 | 0.98 | 0.01 / 0.01 | 0.68 | 0.80 |
| EXAONE-3.0-7.8B-Instruct | ZS | 0.64 | 0.72 | 0.32/0.04 | 0.26 | 0.63 |
| Midm-2.0-Base-Instruct | ZS | 0.55 | 0.6 | 0.28/0.17 | 0.22 | 0.57 |
| Midm-2.0-Base-Instruct | ScriptMind -FT | 0.73 | 0.64 | 0.00 /0.26 | 0.33 | 0.5 |
| chatgpt-4o-latest | ZS | 0.90 | 0.91 | 0.1/ 0.00 | 0.45 | 0.78 |
| gemini-2.0-flash | ZS | 0.70 | 0.77 | 0.29/ 0.00 | 0.39 | 0.77 |
| claude-3-5-haiku | ZS | 0.67 | 0.75 | 0.33/ 0.00 | 0.31 | 0.73 |

FP/FN original denominator chưa được công bố đủ để xác nhận. Hai semantic scores là
LLM-as-a-Judge0–1, không accuracy hoặc thang CSED1–7. ~13% overall và ~51% improvement là
author aggregate claims chưa có công thức tái tính; .98−.90=.08 accuracy, không +13 points.

## Các bảng thống kê và figures

| Archive | Nội dung / nguồn | Diễn giải |
| --- | --- | --- |
| [Table 3](../results/reported/table_03.json) | Group stage means / p.16 | Stage4 p.039;stage5 p.024 omnibus |
| [Table 9](../results/reported/table_09.json) | High-SR transitions / p.25 | Giữ duplicate/malformed IDs, không gộp |
| [Table 14](../results/reported/table_14.json) | Expert–LLM correlations / p.33 | Human–LLM.782–.850;200ZS+200FT;two experts |
| [Table 16](../results/reported/table_16.json) | All FT deltas / p.34 | Không mọi metric/model đều tăng;MidmBase rationale−.07 |
| [Table 18](../results/reported/table_18.json) | Pooled cognitive means/SD / p.36 | Suspicion, relevance, anxiety theo5stages |
| [Table 19](../results/reported/table_19.json) | Repeated-measures ANOVA / p.36 | SuspicionF(4,356)=23.20, p<.001, eta.207 |
| [Table 20](../results/reported/table_20.json) | Tukey stage pairs / p.37 | Giữ dấu published;không tự suy direction khi khác means |
| [Table 21](../results/reported/table_21.json) | Single warning vs control / p.37 | t58=.96, p.339, d.25, CI[-.42,1.22] |
| [Table 22](../results/reported/table_22.json) | Mixed stage×group / p.38 | StageF(4,348)=23.79;interactionF(8,348)=2.15, p.031 |
| [Table 23](../results/reported/table_23.json) | Group stage means/omnibus / p.38 | Lặp Table 3;không pairwise superiority proof |

[Summary JSON](../results/reported/summary.json):571cases,48,229utterances,23,771initial scammer
utterances,22,712balancedCSID. Benign11,356 được công bố; scam11,356 suy từ cân bằng/tổng.
Kappa.91;251transitionsSR≥2;28SR≥20;max74.19 (C, pp.24–25).
98recruited=90main+8preliminary,30/group,5stages,40utterances (E).

Figure 3 thể hiện group trends Table 3. Figure 9 là pooled stage descriptives Table 18. Figure 10
visual comparison có bar heights chưa khớp Table 21; không digitize. Figure 11 là group-stage
patterns Table 23; stage5 ScriptMind5.73 thấp hơn stage4 6.27, không tự sửa để khớp narrative.

Table 21 warning5.13±1.56 vscontrol4.73±1.66 không significant. Stage×group interaction và
stage4/5 omnibus significant không tự chứng minh mọi pairwise difference. Table 20 published
signs được giữ nguyên, không recompute thiếuraw data. Không khẳng định reduced losses, causal effect
riêng predictiontext, field deployment hoặc effectiveness ở MoMo. CSED dùng selected accurate
stimuli, không là uncontrolled live-model performance.

Local generated/mock results tách khỏi archives; fixture accuracy1 và scores.5/.75 chỉ kiểm
orchestration. No `REPRODUCED_LOCALLY` performance result.
