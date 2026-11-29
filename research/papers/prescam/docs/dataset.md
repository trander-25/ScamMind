# Dataset inventory và construction fidelity

Nguồn paper: §4/B pp.4–5,14–15. Source/assets đã pin ở references/resources.yaml và manifests.

| Dataset | Paper/source description | Local evidence |
| --- | --- | --- |
| Original BBB seed |177,989 reports, Feb2024–Nov2025 |Không có raw seed snapshot hợp lệ để reproduce collection |
| Multi-round candidates |25,402 →13,007 sau minimum-round filter |Paper-reported, không local counts |
| Final benchmark |11,573,20categories |Exact cohort/split manifest chưa xác minh |
| Official demo |100 cases |100 unique IDs, all native schema validated;70 scammed/30 not scammed |
| Official COLM supplement |prescam_dataset.json trong publisher ZIP |**12,237 records**,12,237 unique IDs,6,947 scammed/5,290 not scammed;60,389,278bytes |
| PsyScam D2 |Public partial PT annotations |730 rows,9-label taxonomy; related dataset, not PreScam |
| Vietnamese SMS |Primary CC BY4.0 release |2,991 rows;2,193 label0/798label1; positive combines spam/scam |
| Neutral fixture |Project-owned structural markers |One neutral narrative; fixed PT labels/scores only for software tests |

## Public supplement discrepancy

Publisher supplement public URL tải được, SHA-256 archive
`eb885b44ce6859e8e042bb073dc0b76e9bfb930b9029ca78212f37c2b08d65e3`.
JSON hash `d6ae9cb177feb38a19bd25f568fe20b579141423ba6b05f687537cd8ff6d96ef`.
GitHub README vẫn nói full 11,573 on request và mô tả8:1:1 splits. ZIP chứa một dataset JSON,
không original split/boundary-label/checkpoint files. Root fields của first record khớp demo;
**chưa validate toàn bộ12,237 records**, không filtering/model processing hoặc training.
Không đổi tên cohort này thành exact11,573 hoặc tự áp filter để khớp paper.

## Data quality và leakage

Paper dùng retrospective descriptions, có category mismatch, incomplete/single-round reports,
LLM-derived boundaries/PTs và recall/selection bias. Min-two-round curation statement khác
observed-final min3 và code min_rounds3; không suy full filtering logic từ các con số đó.
Official demo đủ20category names nhưng không đại diện class proportions của full benchmark.
PsyScam có label dictionaries và nhiều PII-oriented metadata columns; public không đồng nghĩa
anonymized hoặc production rights. SMS single-message labels không cho stage/PT/action ground truth.

Task1 phải split theo Scam ID trước prefix expansion; case/duplicate checking chỉ exact identity/text,
không chứng minh hết semantic/cross-case leakage. Original ID manifest/seed ordering thiếu nên local
deterministic split khác sklearn source ordering. Không dùng source label `scammed` làm input model.
Task1 negative prefixes là early prefixes của scam-related cases, **không là benign conversations**.

## Storage và use

Raw ở root data/raw/prescam, immutable trong workflow; normalized/processed/private results vào
ignored directories khác. Manifests tracked chỉ hashes, schemas/counts/rights, không narratives.
Loaded reports unreviewed; sanitize_report redacts một số patterns và hash source ID trên working
copy nhưng vẫn automatically_redacted. Chỉ explicit human-reviewed hoặc synthetic sanitized data
được model pipeline/export chấp nhận. Không xử lý cả12k hay gửi reports tới external providers.
Xem [data sources](data_sources.md) để tải lại và xin quyền đúng cách.
