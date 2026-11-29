# Implementation status / Phase 1 report

Trạng thái cập nhật 2026-11-28: **offline implementation đã hoàn thành trong phạm vi có thể tái
hiện từ paper**. Experimental reproduction **chưa thực hiện**; production efficacy, semantic
safety, human/autorater scores và Google business impact chưa được tái lập.

## Đã có

- Source metadata/hash, full-paper review gồm 7 trang/5 figures/2 tables; summary theo toàn bộ sections.
- Spec/traceability, architecture/sequence/data flow, component references, models/schema/data/metrics/results.
- Shared-provider adapters cho Generator, independent Input Safety và schema-guided ICL Extractor.
- Deterministic branches, configurable marker/replies/cap, explicit stop, session/transcript management.
- In-memory SessionRepository/IntelligenceStore, explicit async batch, sanitized failures/manual retry/export.
- CASE published-subset Pydantic model + sáu JSON Schema snapshots, open partial catalogs.
- Synthetic demo, labeled dataset/report format, metric interface và binary/MO exact-match evaluator.
- Prompt manifest/provenance và configs phân tách paper reference/runnable project settings.

## Kiểm tra đã chạy

Windows, Python 3.12.14, uv 0.12.10. Dependencies dùng chung uv.lock; không cài vendor/model stack.

| Kiểm tra | Kết quả thực chạy |
| --- | --- |
| `uv sync --all-packages`, sau đó `uv sync --locked --all-packages` | Build/install member và xác nhận lock nhất quán; 23 resolved packages gồm root virtual project |
| `pytest research/papers/01_case/tests` qua uv package | **24 passed**, không skipped |
| Ruff check vùng src/tests CASE | Pass |
| Ruff format --check vùng src/tests CASE | Pass |
| mypy vùng src/tests CASE | Pass, 25 Python source files |
| `python -m case_reproduction.demo` | Generated → termination → stored transcript → deferred extraction → validated/exported JSON |
| `python -m case_reproduction.export_schemas` | Sáu schema files được tạo, snapshot CASE có test đồng bộ |
| Final audit bằng script một lần | 154 local Markdown links hợp lệ, sáu schema snapshots khớp Python, PDF hash khớp, registry/config đồng bộ, CASE imports đúng boundary và paper results gắn provenance |

Tests ưu tiên schema/cross-field/open catalogs, decision branches/stop/cap, session termination,
parallel calls, invalid safety flag không lộ generator text, complete fake pipeline và invalid
extraction isolation/retry. Metric test
kiểm invalid/missing denominator và synthetic report round-trip, không human/judge score.
Root foundation suite, live API, full research benchmark, dataset processing, training/fine-tuning,
red teaming quy mô lớn và load/E2E tốn kém không chạy trong Phase 1 task này.

## Assumptions và phần chưa thể tái hiện

Chi tiết tại [LIMITATIONS](LIMITATIONS.md). Core paper flow được implement nhưng model behaviors
chỉ scripted, prompts/examples là EXTENSION; literal token/flag/precedence/canned text được chọn
tường minh. Chỉ subset schema gốc có thể khôi phục; complete taxonomy/word cap chưa công bố.
Original golden data/code/rubrics/autoraters/risk models không được cung cấp. Memory store không
đại diện production reliability. Không có capability nào đã promotion hoặc product pipeline change.

## Candidates tái sử dụng

Generator/Safety/Extraction seams, deterministic dispatch, schema-guided extraction, transcript
batch boundary và exact-match evaluation là candidates; phải kiểm chứng semantics/task/domain,
ổn định interface và có ADR trước khi chuyển sang shared capabilities. Không import CASE từ product.

## Trước khi bắt đầu live evaluation

1. Xác minh model/API revision và availability, secret handling, budget, rate/timeout/safety
   settings, adapter capability mapping; không tự thay model paper mà không ghi deviations.
2. Tìm/xin quyền tài nguyên gốc hoặc chọn dataset thay thế có source/license; ghi gap rõ.
3. Chốt complete hoặc partial-schema protocol, uncertainty/invalid handling, prompt versions và taxonomy.
4. Tạo annotation/rubric/adjudication protocol, held-out splits, ICL/test leakage checks và human cohort.
5. Ghi resolved run config/prompt/schema/data/lock hashes, model settings và evaluation evidence.
6. Đo classification trước; subjective safety/quality/utility cần validated human/judge protocol,
   không dùng fake score. Calibrate autorater và báo uncertainty/failure rates khi có điều kiện.
7. Chỉ đánh giá downstream impact khi có hợp đồng/dữ liệu/thí nghiệm phù hợp; không suy từ 21%
   projected paper claim thành loss reduction hoặc kết quả hiện tại.

Không tự bắt đầu live evaluation hoặc integration phase khi kết thúc task offline này.
