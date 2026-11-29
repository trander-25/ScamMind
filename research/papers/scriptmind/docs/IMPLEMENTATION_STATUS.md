# Implementation status — 2026-11-28

Overall: **IMPLEMENTED_NOT_BENCHMARKED**, hoàn thành phạm vi offline khả thi. Không component
experimental nào được đánh EXACTLY_REPRODUCED; full CSID/training/author statistics còn blocked.

| Component | Reproducibility category | Evidence / remaining |
| --- | --- | --- |
| Paper/source/asset review |DOCUMENTED_ONLY |28pages, A–H;7upstream files;pinned manifests/checksums |
| Public asset acquisition |PARTIALLY_REPRODUCED |3related files verified3/8/3;CSID sign-in restricted |
| Native/CSID reader/schemas |IMPLEMENTED_NOT_BENCHMARKED |Keyed/listfixtures validated;full archive format/counts unknown |
| CSIT/parser/sharedprovider |IMPLEMENTED_NOT_BENCHMARKED |Fixed neutral responses;no real inference |
| SBS representation/transitions |PARTIALLY_REPRODUCED |Case/order/catalog checks;original aligned data missing |
| SR/expectedfrequency |PARTIALLY_REPRODUCED |ExplicitSD expression + separate assumption profile;exact estimator missing |
| Classification/judge metrics |IMPLEMENTED_NOT_BENCHMARKED |ID/invalid/denominatorpolicy;fake judge, no human replication |
| QLoRA training |BLOCKED |Paper config/dry-run works;9missing params, no execution backend/weights |
| Cognitive schemas/descriptives/stats |PARTIALLY_REPRODUCED |Standardtests, balanced uncorrected RM;no raw data/GG/bootstrap |
| UI/UX/ethics |DOCUMENTED_ONLY |No mobile app/recording/background monitoring |
| Reported tables |DOCUMENTED_ONLY |Table 2/3/9/14/16/18–23, figure descriptions;author labels |
| Defensive shared boundary |IMPLEMENTED_NOT_BENCHMARKED |Reviewed refs, verification required;not product integrated |
| Cross-paper/product/live evaluation |NOT_APPLICABLE |Explicitly outside current task, no integration |

## Verification record

**32 tests passed, 0 failed, 0 skipped** trong lần chạy cuối. Tests kiểm label mapping, strict
parsing, cross-field validation, native/related loaders, case overlap, ID alignment, metric
denominators, judge score/lineage, defensive export, configuration, training dry-run, mock pipeline,
download guards và các phép thống kê. Repeated/mixed ANOVA có ví dụ tính tay F=11 và F=22.

Các lệnh đã chạy:

```powershell
uv run --locked --package scammind-research-scriptmind --extra statistics pytest research/papers/scriptmind/tests -q
uv run --locked ruff check research/papers/scriptmind
uv run --locked ruff format --check research/papers/scriptmind
uv run --locked mypy research/papers/scriptmind/src
```

Ruff và mypy đã qua; mypy kiểm 12 source files. Demo xuất MOCK_RESULT cho 2 neutral records.
training-dry-run báo BLOCKED với 9 tham số thiếu. inspect-related xác nhận 3/8/3 records;
download-assets xác nhận 3 checksums và full CSID restricted. export-schemas sinh 18 schemas.
Kiểm tra bổ sung xác nhận JSON/YAML hợp lệ, 44 intent headings, không broken local links và
checksums của các assets tải được. So hash baseline: CASE, APP domain và shared source không đổi.

Không chạy original scripts, commercial APIs, GPU inference, training, full benchmark, human
study, red teaming/load tests hoặc suites của paper khác. SciPy/NumPy chỉ dùng cho các ví dụ
thống kê nhỏ; GPU stack chưa cài hoặc kiểm chứng. Runtime mặc định vẫn fake-only.

## Next authorized research work

Xác minh quyền competition/commercial; xin full CSID, aligned SBS, actual settings, variance và
human raw data theo quyền hợp lệ. Pin model/prompt/judge versions, giải quyết discrepancies trước
live evaluation. Product promotion và cross-paper orchestration cần bằng chứng, ADR và yêu cầu
mới. Không tuyên bố đã tái lập hiệu năng SCRIPTMIND hoặc bảo vệ giao dịch MoMo.
