# Sources và provenance

Primary: supplied PDF `D:/Projects/ScamMind/Papers/SCRIPTMIND Crime Script Inference and Cognitive
Evaluation for LLM-based Social Engineering Scam Detection System.pdf`; SHA-256
`2278c82e9a56a49bd4281acb9752d0b59fad8fd0bc1e2b42d6919a6a9d090c6c`.
Publisher download hash **trùng**. Dùng printed pages 11–38; PDF page = printed page − 10.
HTML arXiv 2601.13581v1 hỗ trợ transcription nhưng final PDF là nguồn chuẩn; screenshots đã xem đủ 28 trang.
Secondary Markdown user cung cấp có lỗi +13 percentage points, gọi prototype như deployment và
gộp 98 người vào main study; không dùng thay source gốc.

| Evidence label | Ý nghĩa / mapping root policy |
| --- | --- |
| ORIGINAL_PAPER | Explicit nội dung paper đã pin; EXPLICIT |
| ORIGINAL_CODE | Explicit hành vi source snapshot; EXPLICIT về code, không xác nhận paper parity |
| REPRODUCTION | Implementation độc lập; nêu EXPLICIT/INFERRED/EXTENSION cho assumption cụ thể |
| ADAPTER | Mapping vào shared boundary; EXTENSION, không đổi raw/native method |
| EXTENSION | Bổ sung dự án, không nguyên bản |
| UNVERIFIED | Chưa đủ evidence; nếu paper thiếu sau full review ghi UNDISCLOSED cụ thể |

Official [ACL paper](https://aclanthology.org/2026.eacl-industry.2/),
[ScriptMind](https://github.com/Heedou/ScriptMind), [Law&Order](https://github.com/Heedou/policingai).
Version/hashes/license/path/status từng asset trong ../assets_manifest.yaml. Code source không có
LICENSE; chỉ inspected ignored snapshot, không copy nguyên file vào implementation. Law&Order
README nói CC BY-NC 4.0, CSID README research/non-commercial. Không đồng nghĩa contest/commercial permission.

## References dùng trực tiếp trong phương pháp

| Reference | Metadata / vai trò / locator |
| --- | --- |
| Cornish 1994 | Crimes as scripts, International Seminar on Environmental Criminology/Crime Analysis, pp.30–45; theoretical CSA, §3.2.1/C; DOI không xác minh |
| Everitt & Skrondal 2010 | The Cambridge Dictionary of Statistics, 4th ed., Cambridge University Press; SR/BSA §3.2.2/C; paper không cho variance estimator cụ thể |
| Strom et al. 2018 | MITRE ATT&CK: Design and Philosophy, MITRE technical report; attack technique taxonomy grounding, §3.2.1/C; không Knowledge Graph/RAG |
| Dettmers et al. 2023 | [QLoRA](https://arxiv.org/abs/2305.14314), NeurIPS 36 pp.10088–10115; §3.3 quantized adaptation |
| Chiang & Lee 2023 | [Can LLMs Be an Alternative to Human Evaluations?](https://aclanthology.org/2023.acl-long.870/), ACL pp.15607–15631; judge methodology §4/G |
| PSI 2025 | Law&Order benchmark, pinned repository above; original fraud tasks §3.2/B/F |
| Kim et al. 2026 | SCRIPTMIND, DOI 10.18653/v1/2026.eacl-industry.2; primary paper |

Không download tài liệu bị hạn chế, không nhập algorithm từ citations thành method đã công bố
trong SCRIPTMIND. Stats helper references chính thức ở ALGORITHMS; không dựa vào glossary để
tự đặt estimator rồi gọi exact reproduction.
