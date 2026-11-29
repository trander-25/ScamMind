# External resources và quyền sử dụng

Registry: [resources.yaml](../references/resources.yaml). Asset hashes/paths/counts:
[downloaded_assets.json](../references/downloaded_assets.json). Per-dataset manifests ở data/manifests.
Root research/registry.yaml vẫn là registry papers; catalog ở đây chỉ quản lý external assets,
không tạo hệ thống đăng ký paper thứ hai. Review date:2026-11-28.

## Official PreScam

Trang tác giả [Shang Ma](https://shangma.org/) dẫn tới [KiteFlyKid/PreScam](https://github.com/KiteFlyKid/PreScam).
COLM [proceedings entry](https://proceedings.colm.cc/paper_files/paper/2026/hash/ad15848baa3932c0d2deabf0e11d1dcd-Abstract-Conference.html)
xác nhận publication. Không coi link bên thứ ba là bằng chứng official repo không tồn tại.
Source33files pin SHA8fcb4a…; private snapshot được giữ nguyên. Native demo100 đã validate.
Publisher supplemental ZIP chứa12,237 records, khác paper11,573; đã tải nhưng chỉ metadata inventory.
Các files train/val/test, turn labels và checkpoints của original experiments chưa được cấp.

README yêu cầu liên hệ cả wsun4@nd.edu và sma5@nd.edu, mô tả affiliation, intended research use và
chấp nhận noncommercial/defensive/no redistribution/no re-identification terms. Chưa gửi email
hoặc yêu cầu access thay người dùng. Không tạo request từ credential/account của người dùng.
Không có LICENSE file trong snapshot; intended use không đồng nghĩa unrestricted code grant.

## PsyScam

[Official repo](https://github.com/KiteFlyKid/PsyScam), SHA0e9f004…, public D2.csv730 records,
PTs.csv9labels. Publication: [Findings EMNLP2025](https://aclanthology.org/2025.findings-emnlp.675/),
DOI10.18653/v1/2025.findings-emnlp.675, pp.12623–12637. Full data research-on-request,
không bypass hạn chế. Đã phân tích PTClassification.py, inferencePT.py, LLMExtractor.py và schema.
ScamCompletion/ScamAugmentation chỉ được ghi nhận là chức năng ngoài phạm vi, không đưa vào runtime.
Không có LICENSE file; giữ snapshot private, không vendor source. Labels riêng được map có loss notes.

## BBB

[Scam Tracker](https://www.bbb.org/scamtracker), [published reports](https://bbbmarketplacetrust.org/published-reports/),
[terms](https://www.bbb.org/terms-of-use), [privacy](https://www.bbb.org/privacy-policy) là nguồn chính.
Chưa xác minh một bulk export hợp lệ tương ứng seed177,989. Public report catalogs không phải
CSV/JSON dataset hoặc permission redistribute narratives. Không crawl/call hidden endpoints/CAPTCHA,
không suy công khai là tự do sao chép hàng loạt. Local CSV/JSON import adapter phục vụ authorized
exports; future access qua tác giả/BBB Institute theo thủ tục được công bố, không tự gửi requests.

## Nguồn bổ sung có mục đích rõ

| Resource | Verified scope / restriction | Quyết định |
| --- | --- | --- |
| [Vietnamese SMS primary repo](https://github.com/trannguyenthaituan251209/vietnamese_sms_dataset) |Pinned SHA464a028…, CSV2,991rows, CC BY4.0 theo primary README |Đã tải private; adapter giữ0 legitimate/1 spam-or-scam, không tạo stage/PT labels |
| [TeleAntiFraud dataset](https://huggingface.co/datasets/JimmyMa99/TeleAntiFraud) |Chinese audio/text, Apache2.0 card; HF yêu cầu acceptance/login |Metadata only; không nhận terms, không tải audio/weights hoặc generator tools |
| [TeleAntiFraud official code](https://github.com/JimmyMa99/TeleAntiFraud) |Related multimodal fraud research, khác task progression |Reference only, không import multi-agent synthesis |
| [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) |English ham/spam, không stages/PTs; rights cần kiểm trước acquisition |Reference only, không tải thêm dữ liệu single-message không cần thiết |

Targeted GitHub/Hugging Face/arXiv/COLM/author searches không xác minh standalone PreScam HF
dataset/checkpoint. HF paper page tồn tại nhưng không chứng minh assets tồn tại. `not_found` là
trạng thái search hiện tại, không chứng minh không bao giờ có release. OpenReview không được dùng
thay publisher/author khi chưa xác minh entry khớp. Không tạo URL giả cho tài nguyên còn thiếu.

## Tải lại có kiểm soát

```powershell
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli download-resource --resource-id prescam_demo
```

Các IDs khác nằm configs/downloads.yaml. Hash match thì không tải lại; existing mismatch không ghi đè.
Download chỉ public HTTPS, explicit command, max-size/time, private path và SHA check; không tự unzip,
không tự train hoặc gửi text tới cloud. ZIP nguyên gốc và JSON extracted có hashes riêng trong manifest.
Commercial/competition permissions của PreScam/PsyScam cần xác minh riêng trước MoMo usage.
