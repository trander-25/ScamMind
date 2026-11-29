# Reproduction guide — offline implementation

## Prerequisites và source

Repository checkout, uv, Python 3.12; source PDF/version/hash tại paper.yaml. Không API key,
database, dataset download, SDK hoặc GPU. Workspace member dùng shared packages và một root
lockfile; không tạo env/lock/provider riêng. Root pytest vẫn chỉ collect foundation tests.

Chạy từ repository root:

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-case python -m case_reproduction.demo
uv run --locked --package scammind-research-case pytest research/papers/01_case/tests
uv run --locked --package scammind-research-case ruff check research/papers/01_case/src research/papers/01_case/tests
uv run --locked --package scammind-research-case ruff format --check research/papers/01_case/src research/papers/01_case/tests
uv run --locked --package scammind-research-case mypy research/papers/01_case/src research/papers/01_case/tests
uv run --locked --package scammind-research-case python -m case_reproduction.export_schemas
```

Demo config/fixture đổi qua `--config <path> --fixture <path>`. Prompt manifest/extraction examples
relative theo thư mục config; prompt files relative theo manifest. Tất cả config validate trước
compose. Offline mode reject provider_id khác fake, không có live fallback. File paper_reference
chỉ lưu tri thức, không thể nạp như runtime settings. Source assets chưa được bundle vào wheel.

## Output mong đợi và provenance

Demo trả artifact_kind synthetic_orchestration_demo, scientific_evaluation=false. Hai lượt
interview đi qua generated rồi termination; transcript chứa bốn actual messages, không marker
hoặc hidden prompts; chỉ sau đó explicit batch tạo validated FAKE_JOBS intelligence trong store.
Không có file data hoặc action enforcement được ghi mặc định; export là JSON stdout.
Technical IDs/timestamps đổi giữa runs; fixed responses không có nghĩa artifact byte-identical.

`export_schemas` sinh sáu JSON Schema snapshots trong schemas/ để review/dùng tooling; Python
models là nguồn chuẩn. Sau đổi model, regenerate rồi update DATA_SCHEMA/matrix/callers/test.
Report/evaluation schemas là project extensions, không schema Google được bổ sung âm thầm.

## Experiment records và kết quả

Paper numbers chỉ nằm ở PAPER_RESULTS/experiments/paper_reported.yaml với kind paper_reported.
Hiện không có our experimental results hoặc expected model scores. Unit test metric counts
0.5 trên fixture gồm một correct và một missing chỉ kiểm denominator behavior, không đo efficacy.
`experiments/offline_evaluation.yaml` là specification chuẩn bị, chưa một live runner command.

Khi có experiment thật: ghi run ID, commit/dirty diff, lock hash, source hash, OS/hardware,
resolved config/prompt/schema/data hashes, model revision/params, labels/splits, seeds/budget,
time và artifact paths theo root reproducibility policy. Đừng dùng status offline complete để
đánh dấu experimental reproduction. Checklist tài nguyên còn thiếu trong IMPLEMENTATION_STATUS.
