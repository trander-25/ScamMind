# Reproducibility và commands

Chạy từ repository root, Python3.12, workspace uv.lock duy nhất. Default setup không cài training
stack hoặc SciPy. SciPy/numpy optional để chạy inferential statistics tests.

Môi trường đã kiểm: Python 3.12.14, Pydantic 2.14.4, SciPy 1.18.1, NumPy 2.5.5,
pytest 9.2.0, Ruff 0.17.6, mypy 1.20.2. Đây là versions local trong uv.lock,
không versions được tác giả công bố cho training hoặc inference.

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli mock-demo
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli training-dry-run
uv run --locked --package scammind-research-scriptmind --extra statistics pytest research/papers/scriptmind/tests -q
uv run --locked ruff check research/papers/scriptmind
uv run --locked ruff format --check research/papers/scriptmind
uv run --locked mypy research/papers/scriptmind/src
```

No keys/network/weights required cho demo/tests; optional dependency install cần package index.
Model responses là fixed fixture targets; request UUIDs không xuất report, semantic scores cố định.
Schemas regenerate:

```powershell
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli export-schemas
```

## Acquire / retry hợp lệ

```powershell
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli download-assets
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli inspect-related
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli inspect-dataset --directory data/raw/scriptmind/csid
```

download-assets là explicit network command, không model API: pinned samples checksums, configured
maxbytes/root confinement, no overwrite mismatch, HTML/signin→restricted. Full CSID bị chặn truy cập,
không bypass. Nếu tác giả cấp file hợp lệ, đặt private ignored raw directory, ghi hash/version/
permissions/split statistics vào manifest, không commit raw. Không auto-run training sau download.

Source snapshot giữ read-only trong ignored path; tải lại bằng git clone official URL và checkout
SHA trong repository_manifest vào ignored location sau khi kiểm status của snapshot hiện có.
Không reset hoặc pull đè thay đổi đang có. No LICENSE→chỉ đọc/phân tích, không phân phối lại.
Hash publisher PDF trùng bản local; source/version trong paper.yaml, assets_manifest.yaml.

## Result lineage

`results/reported` chỉ author numbers;mock report stdout dùng neutral fixtures, không ghi đè
archives. Private model outputs/human records để ignored results/processed hoặc root artifacts.
Saved prediction evaluation tính metrics trên input có sẵn, không tự xác nhận nguồn input.
Thực nghiệm sau này phải lưu source commit, asset hashes, splits, model/backend versions, prompts,
decoding, normalization, invalid policy, judge/human selection, budget và limitations.

Hiện không scientific result nào EXACTLY_REPRODUCED. Thiếu full CSID, actual training config,
SBS variance và human raw data khiến original experiments NOT_REPRODUCED/NOT_VERIFIABLE.
Model/code/data licenses và GPU stack compatibility cần resolve trước authorized live phase.
