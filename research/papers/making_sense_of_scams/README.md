# Making Sense of Scams — Multi-Level Alignment

Independent offline research module cho arXiv2604.23973v1 / COMPSAC2026, không autonomous detector.
Đã implement bốn công thức, preprocessing/annotations, prefix analysis/hints và experiment
infrastructure. **Original experiments chưa reproduce**: thiếu original 47boundaries, backend settings,
20study stimuli và human records. Status chi tiết ở [reproducibility](docs/reproducibility.md).

## Chạy offline tại repository root

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-alignment python -m scam_alignment_reproduction.cli demo
uv run --locked --package scammind-research-alignment --extra statistics --extra plots pytest research/papers/making_sense_of_scams/tests -q
uv run --locked --package scammind-research-alignment ruff check research/papers/making_sense_of_scams
uv run --locked --package scammind-research-alignment mypy research/papers/making_sense_of_scams/src research/papers/making_sense_of_scams/scripts research/papers/making_sense_of_scams/tests
```

Demo5 rounds dùng supplied synthetic labels/vectors, không model/API key/GPU/network.
`uv` lần đầu cần tải dependency, extra statistics/plots chỉ SciPy/Matplotlib; không Torch weights.
Config [offline.yaml](configs/offline.yaml) là EXTENSION, alpha0.4 không paper parameter.
Default core không cần SciPy/Matplotlib. Không cài NLP stack mặc định: local model adapters là
optional boundaries, cần tự chuẩn bị spaCy và sentence-transformers cùng pinned local models ở
môi trường nghiên cứu trước khi chạy; adapters chưa được kiểm chứng bằng pretrained inference.

## Dataset và future experiment commands

Đã acquire **83 TXT/5,556,226 bytes**, kiểm tra SHA256 từng file. Raw ở ignored
`data/raw/multi_level_alignment/lovefraud02/v1/files/`, original names/bytes giữ nguyên.
[Acquisition manifest](resources/lovefraud02_acquisition.json) lưu URL/hash/encoding candidates.
78 filesUTF8,5 filescp1252; không decode với errors=ignore. CC BY4.0, Pamela Faber2024;
ngày kiểm tra2026-11-28. Đây là hội thoại researcher-aware; xem [dataset docs](docs/dataset_documentation.md).

Explicit acquisition command (có network, không chạy trong tests/demo):

```powershell
uv run --locked python research/papers/making_sense_of_scams/scripts/acquire_lovefraud.py
```

Chuẩn bị speaker mapping JSON với exact native label→A/B, chọn encoding theo manifest và review
block boundaries. `ingest` ghi normalized conversation ra local ignored path; không print text.

```powershell
uv run --locked --package scammind-research-alignment python -m scam_alignment_reproduction.cli ingest --path <native-txt> --conversation-id <pseudonymous-id> --speaker-map <mapping-json> --encoding cp1252 --output <new-local-conversation-json>
uv run --locked --package scammind-research-alignment python -m scam_alignment_reproduction.cli annotation-template --conversation <local-conversation-json> --output <new-local-annotation-json>
uv run --locked --package scammind-research-alignment --extra statistics --extra plots python -m scam_alignment_reproduction.cli experiment-1 --inputs <reviewed-input-manifest-json> --config <resolved-runtime-yaml> --features <content-hash-feature-store-json> --output <new-local-run-directory> --run-id <unique-run-id> --plots
uv run --locked --package scammind-research-alignment --extra statistics python -m scam_alignment_reproduction.cli study-evaluate --records <human-study-records-json> --output <new-local-report-json> --run-id <unique-run-id>
```

Các `<...>` là placeholders bắt buộc thay, không phải lệnh đã chạy trên realdata. Input examples
ở [examples](examples/README.md). Thay `--features` bằng `--parser-path <local-spacy-directory>
--encoder-path <local-encoder-directory>` khi môi trường/model rights/settings đã chuẩn bị. Không
fallback từ missing models sang fixtures. Manual boundary required; annotation uncertain/no-request
được loại rõ, source checksum mismatch fail. `boundary_round_policy` mặc định reject; nếu muốn
bỏ unmatched leadingB/trailingA phải chọn `drop_unpaired_edges` tường minh và báo policy trong run.
Không overwrite existing report/run. Giữ mọi realdata/annotation/feature/report ở ignored locations.

## Bản đồ tri thức và implementation

| Nhu cầu | Điểm vào |
| --- | --- |
| Paper theo từng section/RQs/findings | [paper summary](docs/paper_summary.md), [metadata](paper.yaml) |
| Equations/undefined handling | [math](docs/mathematical_formulas.md) |
| Technical spec/components/architecture | [methodology](docs/methodology.md), [components](docs/components.md) |
| Native data/manual annotations | [dataset](docs/dataset_documentation.md) |
| Metrics/statistics/human protocol | [experimental design](docs/experimental_design.md), [reported results](docs/original_results.md) |
| Resources/code discovery/rights | [catalog](resources/resource_catalog.md), [machine manifest](resources/manifest.json) |
| Contracts/JSON Schema | [schema docs](schemas/README.md), [Pydantic source](src/scam_alignment_reproduction/schemas.py) |
| Traceability/status/gaps | [reproducibility matrix](docs/reproducibility.md), [decisions](docs/implementation_decisions.md), [limits](docs/limitations.md) |
| Báo cáo hoàn thành và verification | [implementation report](docs/implementation_report.md), [commands/results](results/verification.json) |
| Related work/futureproduct/Vietnamese | [related work](docs/related_work.md), [integration](docs/scammind_integration.md) |

Public entrypoint `scam_alignment_reproduction.analyze`; independent functions trong alignment/;
DI interfaces trong interfaces.py. Shared Conversation adapter không đổi shared contracts.
CASE/APP/SCRIPTMIND/PreScam source giữ nguyên; không capabilities promotion hoặc product integration.
Research template topics được map đầy đủ qua bảng trên, không tạo prompts/agent/provider giả.
