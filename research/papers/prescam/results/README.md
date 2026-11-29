# Result lineage

`reported/` chỉ số liệu tác giả và source/version locators. Primary arXiv-v1 tables tách khỏi
conference additions; không thay bằng mock results. `verification.json` là actual software checks,
không scientific model performance. Mock outputs/processed private runs nằm ignored `local/`
hoặc root artifacts; không raw reports, identifiers hay human records trong Git/logs.

Future measured/reproduced result cần run ID, authorized dataset/checkpoint/prompt/split manifest,
metric profile và provenance. Chạy một metric trên input có sẵn không tự xác minh source hoặc
tương đương original experiment. Xem docs/metrics.md và docs/reproducibility.md.
