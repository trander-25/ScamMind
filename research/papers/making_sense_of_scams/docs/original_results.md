# Paper-reported results — không phải local reproduction

Nguồn duy nhất của số liệu: P1 arXivv1 §IV p3–6, TableI/Fig3/Fig4. Machine-readable archive:
[paper_reported.json](../results/original/paper_reported.json). Không có reproduction arrays/curves
được tạo từ figure; không báo synthetic demo như experiment.

| Hint | Type | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| 0 | No Hint | .56 | .67 | .61 |
| 1 | Keyword-Triggered Alerts | .59 | .67 | .63 |
| 2 | Low-Level | .62 | .77 | .69 |
| 3 | High-Level | .64 | .77 | .70 |
| 4 | Multi-Level | .81 | .83 | .82 |

TableI p5 là aggregate **human** final decisions. Five-condition Friedman và pairedWilcoxon
participant-level n30 **p>.05**, cả overall và pairwise detection comparisons không significant.
Không có raw counts hoặc exactp để tự tính lại. .25/.16/.21 là absolute differences vsHint0;
không chuyển thành percent relative gain hoặc fraud loss impact.

Exp1 §IV.A p3–4/Fig3: original83,avg637.67 messages, retained47×40 rounds/80 mergedmessages.
Lexical~.03–.05, syntactic~.38; high-level roughlystable first30then decline final10. Wilcoxon
median temporalρ0, n47: low-levelp>.05, high-level negativep<.001. Không exactρ/p/CI values.
Figure1 p3 là conceptual example, Figure2 là screenshot UI; không số liệu benchmark bổ sung.

Fig4 p5–6 confidence95%CI: NoHint onset~11 plateau~17 final~8; Keyword similar timing final~9;
Multi onset~8 plateau~13 finalapproaching10. Approximate descriptions từ authors, không digitized
curve. Confidence omnibus and multi vsbaselinesp<.001. Objective improvement cần largerstudy;
confidence có thể tạo over-reliance, không bằng accuracy. Không production results hoặc checkpoint.
