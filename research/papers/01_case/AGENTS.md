# Quy tắc CASE research package

Kế thừa [root AGENTS](../../../AGENTS.md). File này là quy tắc bổ sung cho template và bản copy
trong research package. Phạm vi hiện tại là Phase 1 offline CASE; không tự mở live evaluation.

Đọc docs/IMPLEMENTATION_STATUS.md để biết phần đã có; docs/COMPONENTS.md để chọn đúng module;
docs/TECHNICAL_SPEC.md và TRACEABILITY_MATRIX.md để đối chiếu yêu cầu; PDF v2 là nguồn chuẩn.
Không dùng bản Markdown phụ để ghi đè enum/metrics từ PDF. Schema công bố chỉ là subset mở.
Marker <CASE_END>, labels SAFE/HIGH_SEVERITY/CONTEXTUAL, prompts và memory batch đều là
project choices có provenance, không gọi nguyên bản Google. Nếu sửa Pydantic models, regenerate
schemas bằng module export_schemas và update DATA_SCHEMA/test snapshot.

- Đọc README, paper.yaml, source version, technical spec và traceability trước sửa method.
- Phân loại mỗi requirement EXPLICIT/INFERRED/UNDISCLOSED/EXTENSION; ghi source locator.
  Chưa đọc nguồn phải ghi not_assessed, không biến thành UNDISCLOSED hoặc EXPLICIT.
- Không tự viết missing prompts, model IDs, hyperparameters, datasets hoặc labels rồi gọi là
  phương pháp nguyên bản. Ghi assumptions/deviations và config riêng cho extension.
- Không import implementation paper khác hoặc product pipeline; dùng neutral interfaces qua DI.
- Test nhỏ, offline mặc định. Không tải dataset, gọi LLM, fine-tune hoặc benchmark khi chưa được yêu cầu.
- Giữ riêng paper-reported, our measured, expected và synthetic outputs.
- Đồng bộ spec, traceability, implementation status, paper.yaml và registry khi tiến độ thay đổi.
- Tài nguyên chưa assessed khác với unavailable/undisclosed. Không khẳng định reproduction
  complete khi source, resources hoặc verification còn thiếu.
- Product integration cần evaluation evidence và ADR; không đưa code paper vào product trực tiếp.
