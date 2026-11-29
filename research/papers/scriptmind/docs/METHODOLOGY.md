# Methodology và ranh giới tái hiện

| Bước | Nội dung original | Local | Provenance / nguồn |
| --- | --- | --- | --- |
| Thu dữ liệu | Korean prosecutor impersonation cases | Chỉ read-only 3 related sample files | EXPLICIT / ORIGINAL_PAPER §3.2; actual files trong manifest |
| Intent annotation | Expert one-selected-utterance/one-intent SBS | Typed row, case / order / catalog validation | EXPLICIT concept, REPRODUCTION schema / B, C |
| Build CSID | Partial context + class/continuation/rationale, balanced | Native/instruction/GT models và reader; full splits thiếu | EXPLICIT concept; ORIGINAL_CODE README shape / B.4, Table 7 |
| Learn CSIT | QLoRA open models | Paper config + validation/dry-run | EXPLICIT settings §3.3; UNDISCLOSED missing params |
| Inference | Context/scenario → 3 outputs | Shared provider injection + fake only | EXPLICIT Table 8; REPRODUCTION prompt paraphrase |
| Technical eval | Binary + semantic judge, human correlation | Stored-ID metrics, judge interface/mock, Pearson/Kappa | EXPLICIT §4, G; standard formulas là REPRODUCTION |
| Cognitive eval | Three-group five-stage simulation | Protocol schema, Likert records, standard stats | EXPLICIT E, H; no participant data |
| Product use | Concept awareness UI | Documentation/defensive boundary only | ADAPTER/EXTENSION; A |

Native labels và record fields giữ ở raw model; canonical mapping nằm normalization.py.
Không coi sample IDs là case IDs. Với thiếu case metadata, exact-text duplicate detection chỉ
phát hiện trùng nguyên văn, không chứng minh hết leakage do prefix hoặc paraphrase.

Behavior Sequence Analysis độc lập CSIT runtime: annotation → within-case ordered intents →
transition counts. Eq1 cần predicted frequency và SD; local không có đủ dữ liệu để chọn estimator
gốc. Profile Pearson-independence được đặt tên riêng. Standard ANOVA không được gọi là tái lập
JAMOVI/GG/bootstrapping của paper. Các assumptions và status đi vào report, không giả thành số đo.

Đường nguồn: PDF final > code pinned/actual assets theo nội dung tương ứng > arXiv HTML hỗ trợ >
Markdown intake. Khi nguồn khác nhau, lưu [discrepancies](DISCREPANCIES.md), không dùng một nguồn
để âm thầm ghi đè nguồn còn lại. Hai vocabulary provenance được ánh xạ ở references/README.md.
