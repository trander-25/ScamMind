# Nguồn và cách đối chiếu

Nguồn chuẩn là PDF người dùng cung cấp, giữ nguyên tại `source.local_pdf` trong
[paper.yaml](../paper.yaml). SHA-256: `35cbb25e4848864ea46cf151b5e80992ea18053130017e1943142e84a9b4c20f`.
PDF metadata và nhãn dọc trang 1 cùng ghi **arXiv:2508.19932v2, 1 May 2026**; 7 trang,
5 figures, 2 tables. Năm công bố đầu tiên 2025 khác ngày phiên bản v2 năm 2026.
Authors/affiliation được lưu đầy đủ trong metadata. License PDF: CC BY 4.0.

[Canonical v2](https://arxiv.org/abs/2508.19932v2) và
[bản xuất bản IEEE](https://doi.org/10.1109/BigData66926.2025.11402424) dùng xác minh metadata;
không thay nội dung PDF đã pin hash. Locator `p.N` luôn là **trang PDF 1–7**,
không phải proceedings pages 2177–2183.

Đã đọc toàn bộ text và kiểm tra render từng trang. Bản Markdown kèm PDF là tài liệu phụ:
Markdown ghi LOTTERY_FRAUD nhưng Fig.3 là FAKE_LOTTERY; cách diễn giải 21% bỏ qua từ projected
ở §VI-B; autoraters không chỉ là future work vì §V-E đã mô tả steady-state process.

## References liên quan trực tiếp tới phương pháp

Đây là dependency tri thức CASE nhắc đến, không phải code/model/dataset nội bộ được phát hành.

| Ref trong CASE | Vai trò | Phạm vi kiểm tra |
| --- | --- | --- |
| [1] Gemini, arXiv:2312.11805 | Model family/base safeguards | Bibliography và §IV-B; không suy ra exact API ID |
| [3] Generative IE survey, arXiv:2312.17617 | Cơ sở few-shot extraction | Bibliography/§II; không là prompt nguồn |
| [5] [Red Teaming Language Models](https://arxiv.org/abs/2209.07858) | Human adversarial tests | CASE §V-B và reference metadata; không tải attack dataset |
| [9] [Trust & Safety of LLMs](https://arxiv.org/abs/2412.02113) | Tham chiếu đoạn golden dataset/ICL | §IV-E; không chứng minh Google golden dataset public |
| [12] [Foundational Autoraters](https://arxiv.org/abs/2407.10817) | Cơ sở automatic evaluation | §V-E; không chứng minh CASE dùng chính xác FLAMe |
| [16] Evaluation approaches, arXiv:2406.03339 | Human ground truth | §V-A; không có expert rubric nội bộ |
| [6], [18] Payment fraud frameworks | Ví dụ downstream ở §VII-A | Bibliography; không có Google enforcement algorithm |

Không nhập phương pháp các paper trên vào CASE. Không copy full PDF/dataset vào Git;
render/extracted text tạm ở `artifacts/case_source_review/` đã ignore. Mọi prompt/fixture do
dự án thêm có provenance riêng, không gọi nguyên bản Google.
