# Technical specification

EXPLICIT luôn trỏ PDF v2 trong [references](../references/README.md). Đặc tả được lập trước
code; trạng thái tại [TRACEABILITY_MATRIX](TRACEABILITY_MATRIX.md). Nhóm X là thiết kế tái hiện,
không phải chi tiết Google được khôi phục chính xác.

| ID | Provenance / source | Behavior, I/O, constraints | Acceptance criteria |
| --- | --- | --- | --- |
| CASE-R01 | EXPLICIT §IV-A p.2, Fig.1 p.3 | Interview trước, extractor batch bất đồng bộ sau | submit không gọi extractor; closed transcript pending tới process_pending |
| CASE-R02 | EXPLICIT §IV-A p.2, Fig.2 p.3 | Generator/Safety nhận input+history song song | Hai calls khởi động trước khi call kia hoàn tất; safety không nhận generator output |
| CASE-R03 | EXPLICIT §IV-C p.2 | Generator hỏi về MO, role/examples/guidelines/success criteria; prompt-based | Prompt asset độc lập; history là payload; model từ config |
| CASE-R04 | EXPLICIT §IV-C p.2 | Không hứa refund/advice, stay on topic, respect stop | Prompt constraints; explicit stop đóng ngay; semantic compliance chưa đo |
| CASE-R05 | EXPLICIT §IV-D pp.2–3, §V-B p.4 | Base safeguards, parallel input filter, guided prompts; high/contextual tiers | Filter độc lập; base safeguards blocked bởi fake |
| CASE-R06 | EXPLICIT Fig.2 p.3 | Termination, canned khi unsafe, generated khi safe+valid | Branch tests; unsafe không phát tán generated text |
| CASE-R07 | EXPLICIT §IV-A p.2, Fig.3 p.5 | Termination token kết thúc và lưu full transcript | Không hiện marker; lưu user/assistant thực sự trao đổi |
| CASE-R08 | EXPLICIT §IV-E p.3 | Extractor nhận transcript, schema-guided ICL, JSON | Schema/examples trong prompt; validate trước lưu |
| CASE-R09 | EXPLICIT Table I p.4, Fig.3 p.5 | Bốn fields, required/optional, published values, NOT_SCAM only when False | Required/strict bool/one-way validation; enum mở |
| CASE-R10 | EXPLICIT §IV-A/F pp.2/4 | Intelligence vào store cho manual/automated downstream | Store/export only; không quyết định fraud |
| CASE-R11 | EXPLICIT §IV-B p.2 | Gemini 2.0 Flash cả ba; Pro cho R&D benchmarks | Reference config riêng; runnable chỉ fake |
| CASE-R12 | EXPLICIT §V-A/D pp.4–5 | Expert raters/golden set; binary/multiclass accuracy; optional fields không scored | Label format, metric interface, exact-match counts; không fake judge score |
| CASE-R13 | EXPLICIT §V-B/C/E pp.4–5, Fig.4 p.6 | Structured evals/red teaming/human/autorater calibration | Lưu protocol; expert/judge execution documented only |
| CASE-R14 | EXPLICIT §VI pp.5–6, Table II/Fig.5 p.6 | Đúng metrics/samples, tách projected impact | YAML paper_reported, không coi là score implementation |
| CASE-U01 | UNDISCLOSED §IV-C/D/E | Prompt text, actual token, classifier labels, branch precedence, canned text | Không gọi extension là original |
| CASE-U02 | UNDISCLOSED Table I | Full schema/enums, word cap, surface list | Open subset, summary cap null |
| CASE-U03 | UNDISCLOSED §IV-B/§V | Exact API revisions/parameters, full golden set/splits, expert rubric/autorater prompt | Ghi gaps; không tự điền tham số paper |
| CASE-U04 | UNDISCLOSED §IV-F | Risk/enforcement algorithms và financial-loss effect | Export boundary, không thuật toán bịa |
| CASE-X01 | EXTENSION, R03/R08/U01 | Project prompts v0.1.0, synthetic ICL; data ở user role | Metadata purpose/variables/output/version/rationale/source/limits |
| CASE-X02 | EXTENSION, U01 | stop > missing safety > unsafe > turn cap > generator validity/termination; fail closed | Branch tests, blank/malformed không hiện raw output |
| CASE-X03 | EXTENSION, R07 | In-memory snapshots, per-session asyncio lock, technical UUIDs, max 12 user turns | Không mất history; closed reject; cap có reason |
| CASE-X04 | EXTENSION, R01/R10 | Manual async bounded batch; sanitized failure records, pending retry, idempotent result key | Lỗi một transcript không dừng batch; không retry vô hạn |
| CASE-X05 | EXTENSION, R09/U02 | Frozen/extra-forbid/strict subset, optional null nội bộ bỏ khi export, nonblank | Pydantic/JSON Schema đồng nhất; không gọi Google policy |
| CASE-X06 | EXTENSION, R12 | Exact-match formula chuẩn; missing/invalid sai trên toàn denominator | correct/total/invalid; reject empty/duplicates; fixture report tagged |

Coverage orchestration không chứng minh model fidelity. Chất lượng ngôn ngữ/safety/accuracy
thực tế chưa đo. Schema adapter khác phải ghi mapping/mất thông tin; không thay schema CASE để
phục vụ ScamMind trong bản reproduction.
