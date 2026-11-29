# FraudRecon design review

Upstream https://github.com/Henryhe09/FraudRecon, commit
`2a7ce10509784661fa1f48a73c4761a7b77192b0`, thu ngày 2026-11-29.
Local source tại upstream/ được ignore và loại khỏi submission. Không có LICENSE tại root tree.
Không chạy benchmark, NDRR, dataset download hoặc audio generation.

Đã review README, docs/ARCHITECTURE.md, bench/README.md, eval_tasks.yaml,
category_classification/phase_identification prompts và signal_rules.txt. T1–T5 được dùng để thiết kế
product output, implementation và prompt viết độc lập. Mapping chi tiết ở
[product research matrix](../../../docs/research/RESEARCH_INTEGRATION_MATRIX.md).

Title do user cung cấp `Every Victim Tells a Dialogue: Reconstructing 80K Audio-Text Anti-Fraud
Conversations from Case Narratives`, DOI 10.1145/3767308.3835796. Review hiện tập trung official
source, chưa full-paper reproduction. Dataset 80K và original metrics chưa được reproduce.
