# PreScam research instructions

Áp dụng cùng root AGENTS.md. Đọc README, docs/architecture.md, docs/implementation_status.md
và docs/traceability_matrix.md trước khi sửa; đọc spec của component liên quan.

- Primary reproduction profile là PDF arXiv v1 người dùng cung cấp; COLM final và source snapshot
  là nguồn đối chiếu có version riêng. Không trộn Table 9 v1 với Table 9 final.
- Giữ native schema/demo metadata riêng với normalized schema và extensions. Không ép benign
  context phải có PT hoặc scam stage. Termination proximity không phải scam/loss probability.
- Chỉ phân tích observation có nguồn; không runtime continuation generation hoặc deception tools.
- Raw/demo/PsyScam data và upstream snapshots phải ignored; không log text/PII hoặc upload.
- Provider qua shared LLMProvider; default fake. Không API, model downloads, training hoặc benchmark
  thật ngoài yêu cầu. Không chạy scripts upstream tự động.
- Code upstream không có LICENSE file: lưu reference/manifest và independent implementation;
  không mặc định quyền redistribution. Tuân thủ data-use restrictions, không re-identification.
- Mọi thay đổi behavior/schema/config/algorithm cập nhật docs, traceability, status và changelog.
  Assumptions dùng EXPLICIT/INFERRED/UNDISCLOSED/EXTENSION; kết quả paper tách local/mock.
- Không import CASE/SCRIPTMIND implementation hoặc sửa product pipeline. Reuse shared contracts;
  promotion/cross-paper orchestration cần evaluation và ADR riêng.
- Chạy tests nhỏ, Ruff/mypy theo vùng sửa. Không đánh implemented cho config/interface chưa chạy.
