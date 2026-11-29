# Paper-reported results — primary arXiv v1

Các bảng dưới được chuyển từ supplied PDF arXiv:2605.12243v1 (25 pages),
đối chiếu trực quan Tables 1–9. `PAPER_REPORTED`, `locally_reproduced:false`;
không phải results của local implementation. Machine-readable files giữ column names,
rows, conditions/source/version; definitions ở Table 3–4 được paraphrase thay nguyên văn.
Null trong delta/merged win rows biểu diễn ô không áp dụng, không dữ liệu bị thiếu của model.

## Table 1 — Table 1, p.8

[JSON archive](../results/reported/table_01.json)

| Method | AUC (%) | AUPR (%) | AT@FPR10% | AUC delta | AUPR delta | AT delta |
| --- | --- | --- | --- | --- | --- | --- |
| position only | 77.6 | 53.3 | 1.76 | — | — | — |
| TF-IDF | 81.1 | 61.6 | 1.58 | 3.5 | 8.3 | -0.18 |
| mlp tfidf | 79.6 | 59 | 1.6 | 2 | 5.7 | -0.16 |
| mlp embed | 81.6 | 61.9 | 1.57 | 4 | 8.6 | -0.19 |
| LSTM | 79.5 | 56.5 | 1.73 | 1.9 | 3.2 | -0.03 |
| hierarchical | 79.5 | 60.2 | 1.6 | 1.9 | 6.9 | -0.16 |
| transformer | 79.6 | 56.7 | 1.71 | 2 | 3.4 | -0.05 |
| Bert | 83.4 | 65.6 | 1.5 | 5.8 | 12.3 | -0.26 |
| GPT-4O-MINI | 67.4 | 44.9 | 1.8 | -10.2 | -8.4 | 0.04 |
| DEEPSEEK-V3.2 | 69.9 | 47.3 | 1.74 | -7.7 | -6 | -0.02 |
| QWEN3-235B-A22 | 68.7 | 45.2 | 1.33 | -8.9 | -8.1 | -0.43 |
| GROK-4.1-FAST | 63.3 | 41.9 | 2.03 | -14.3 | -11.4 | 0.27 |

## Table 2 — Table 2, p.8

[JSON archive](../results/reported/table_02.json)

| Setting | Method | AHit (%) | PTHit (%) | BERTScore | ROUGE-L | Precision |
| --- | --- | --- | --- | --- | --- | --- |
| Unlimited | GPT-5-CHAT | 71.84 | 58.23 | 0.8603 | 0.1508 | 0.7323 |
| Unlimited | GPT-4O-MINI | 65.15 | 57.55 | 0.8593 | 0.1446 | 0.7166 |
| Unlimited | CLAUDE-SONNET-4.5 | 79.36 | 53.76 | 0.8526 | 0.1343 | 0.7052 |
| Unlimited | DEEPSEEK-V3.2 | 75.8 | 60.43 | 0.8439 | 0.1134 | 0.5377 |
| Unlimited | LLAMA-3.3-70B | 74.8 | 55.59 | 0.8527 | 0.1379 | 0.6732 |
| Limited | GPT-5-CHAT | 57.53 | 50.91 | 0.868 | 0.1865 | 0.6673 |
| Limited | GPT-4O-MINI | 40.45 | 45.63 | 0.874 | 0.2075 | 0.5963 |
| Limited | CLAUDE-SONNET-4.5 | 63.93 | 43.22 | 0.8661 | 0.1896 | 0.7345 |
| Limited | DEEPSEEK-V3.2 | 63.57 | 49.67 | 0.8567 | 0.1588 | 0.7121 |
| Limited | LLAMA-3.3-70B | 52.52 | 46.43 | 0.8686 | 0.1976 | 0.6918 |

## Table 3 — Table 3, p.14

[JSON archive](../results/reported/table_03.json)

| Principle | Description (paraphrase) |
| --- | --- |
| Authority | Preference for credible authority |
| Phantom Riches | Desire triggered by apparent rewards |
| Fear and Intimidation | Threat-driven interference with deliberation |
| Liking | Affinity and perceived similarity |
| Urgency and Scarcity | Pressure from limited time or availability |
| Pretext and Trust | Fabricated context used to establish credibility |
| Evoking Social Norms | Obligation, helpfulness and reciprocal norms |
| Consistency | Pressure to remain consistent with prior commitments |
| Social Proof | Reliance on apparent behavior of others |

Descriptions paraphrased; original definitions remain in PDF, not altered labels.

## Table 4 — Table 4, p.17

[JSON archive](../results/reported/table_04.json)

| Dimension | What it measures (paraphrase) |
| --- | --- |
| PT Accuracy | Correctness/completeness of labels |
| Summary Quality | Source faithfulness |
| Round Structure | Round and role separation |
| Verbatim Accuracy | Exact quotations |
| Winner (Head-to-head) | A better / Equal / B better |

## Table 5 — Table 5, p.17

[JSON archive](../results/reported/table_05.json)

| Metric | Pre | Post | Delta |
| --- | --- | --- | --- |
| Mean Score (max 8) | 7.1 | 7.37 | 0.27 |

## Table 6 — Table 6, p.17

[JSON archive](../results/reported/table_06.json)

| Metric | R1 Pre | R1 Post | R1 Delta | R2 Pre | R2 Post | R2 Delta | R3 Pre | R3 Post | R3 Delta |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Mean Score (max 8) | 6.59 | 7.01 | 0.42 | 7.33 | 7.48 | 0.15 | 7.365 | 7.605 | 0.24 |
| PT Accuracy | 1.135 | 1.38 | 0.245 | 1.675 | 1.735 | 0.06 | 1.545 | 1.685 | 0.14 |
| Summary Quality | 1.805 | 1.905 | 0.1 | 1.95 | 1.98 | 0.03 | 1.94 | 1.99 | 0.05 |
| Round Structure | 1.87 | 1.9 | 0.03 | 2 | 2 | 0 | 1.96 | 1.985 | 0.025 |
| Verbatim Accuracy | 1.78 | 1.825 | 0.045 | 1.705 | 1.765 | 0.06 | 1.92 | 1.945 | 0.025 |
| Post Wins (%) | — | 53 | — | — | 37 | — | — | 38.5 | — |
| Pre Wins (%) | 27 | — | — | 31 | — | — | 22 | — | — |
| Equal (%) | 20 | — | — | 32 | — | — | 39.5 | — | — |

Win/tie rows placed in respective condition columns for explicit layout; source prints one proportion per reviewer.

## Table 7 — Table 7, p.18

[JSON archive](../results/reported/table_07.json)

| Metric | Value |
| --- | --- |
| Total actions rated | 199 |
| Action-level agreement | 0.92 |
| Cohen kappa | 0.774 |
| Precision | 0.935 |
| Recall | 0.96 |
| F1 | 0.948 |
| Full case agreement | 86/100 (86.0%) |

## Table 8 — Table 8, p.18

[JSON archive](../results/reported/table_08.json)

| Bucket | n | Agreement | Kappa |
| --- | --- | --- | --- |
| GT actions = 1 | 43 | 0.884 | 0.741 |
| GT actions = 2-3 | 103 | 0.922 | 0.761 |
| GT actions = 4+ | 53 | 0.943 | 0.822 |
| Original=Hit, Reviewer=Hit | 145 | — | — |
| Original=Hit, Reviewer=Miss | 6 | — | — |
| Original=Miss, Reviewer=Hit | 10 | — | — |
| Original=Miss, Reviewer=Miss | 38 | — | — |

Confusion counts imply reported precision/recall orientation original=reference, reviewer=prediction; preserve labels.

## Table 9 — Table 9, p.22

[JSON archive](../results/reported/table_09.json)

| Threshold | Precision | Recall | F1 | Triggered (%) |
| --- | --- | --- | --- | --- |
| 0.5 | 0.905 | 0.964 | 0.934 | 90.6 |
| 0.6 | 0.911 | 0.954 | 0.932 | 89.1 |
| 0.7 | 0.917 | 0.934 | 0.925 | 86.7 |
| 0.8 | 0.929 | 0.908 | 0.918 | 83.2 |
| 0.9 | 0.944 | 0.849 | 0.894 | 76.5 |

V1 Table 9 becomes final Table 11; not final pilot Table 9.

## Experimental conditions và limits

Task1:80/20 split by Scam ID, no validation, source code pair-training/all-prefix-testing, k1,
scammed-only default. V1AUC wording khác codeROC-AUC. AT threshold chọn trên test cùng FPRtarget,
fired-case mean cần coverage; không wallet false-positive rate. Author Table 1 values không phải local run.

Task2:Unlimited dự đoán remaining scammer actions từ prefix; Limited được cấp gold action count.
Judge action/PT metrics order-insensitive; BERTScore/ROUGE-L auxiliary, không bảo đảm faithful/temporal
forecast. Không đưa generation pipeline/prompt vào runtime. All 10 model-setting rows được giữ.

Boundary epoch10 reports accuracy.884, F1.934, AUC.881 (§H.2p.22),
khác operating point threshold.9(Table 9F1.894). Không gộp chúng thành cùng run threshold quality.

## Other reported quantities và figures

[Summary JSON](../results/reported/summary.json) giữ construction177,989→25,402→13,007→11,573;
20categories, Employment31.6%, Phishing12.3%; engagement3–15, mean3.87;
narrative mean274.7words, median208, max10,266. Các con số là author-reported, không local counts.

Human QC: 200 cases, 3 reviewers, blind pre/post A/B, 4 scores 0–2, tổng 8. Judge validation: 100 cases/199 actions,
per-case AHit absolute difference .081. Reflection mean 7.10→7.37 không per-record improvement guarantee;
Post-win R1/R2/R3=53/37/38.5%, ties20/32/39.5%.

Figure 1 là narrative→staged structure; Figure 2 là source-grounded/nonempty-PT validity; Figure 3
category-levelAHit/PTHit variation không digitized exact numeric table; Figures4–5 length/PT patterns;
Figure 6 là blind-paired review UI. Không tái xuất raw sensitive case examples.

## Version distinction

COLM final 28 pages giữ main results nhưng thêm model-choice pilot(Table 9), k-window ablation(Table 10),
boundary sweep đổi thành Table 11. Final-derived values lưu riêng `conference_additions.json`,
không ghi đè primary-v1 Table 9. Supplemental JSON 12,237 records khác reported cohort 11,573;
không dùng để tuyên bố đã reproduce benchmark. Không có local model performance hoặc loss-reduction claim.
