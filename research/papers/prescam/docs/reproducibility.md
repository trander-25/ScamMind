# Reproducibility guide

Chạy từ repository root với Python3.12, một uv.lock chung. Core không Torch/Transformers/vendorSDK;
optional `classical` extra thêm sklearn và numeric dependencies để chạy metric tests. Source assets
prompt/config dùng checkout paths, chưa bundle wheel. Training dependencies ở optional-requirements.txt
chưa resolve/verify chung với GPU stack; không cài mặc định.

```powershell
uv sync --locked --all-packages
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli mock-demo
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli training-dry-run
uv run --locked --package scammind-research-prescam --extra classical pytest research/papers/prescam/tests -q
uv run --locked ruff check research/papers/prescam
uv run --locked ruff format --check research/papers/prescam
uv run --locked mypy research/papers/prescam/src
```

Demo có5 scripted shared fake requests,3neutral structural rounds, no actual detection. Để kiểm export
ra một file mới trong ignored artifact directory:

```powershell
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli mock-demo --export artifacts/prescam_demo/normalized.jsonl
```

Export mode exclusive:create new, no overwrite và không ghi trong raw directories. Re-run cần chọn
path mới hoặc tự quản lý artifact cũ; không destructive cleanup. File chứa neutral fixture chain,
không official dataset. Processing real reports cần usage authorization và recorded human privacy
review; không biến tự động redaction thành privacy certification.

Môi trường đã kiểm: Python 3.12.14, Pydantic 2.14.4, scikit-learn 1.9.1, NumPy 2.5.5,
SciPy 1.18.1, pytest 9.2.0, Ruff 0.17.6, mypy 1.20.2. Đây là versions local được lock,
không phải reconstructed original paper environment.

## Inspect/export resources

```powershell
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli inspect-native
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli inspect-local --path data/raw/prescam/psyscam/D2.csv
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli export-schemas
uv run --locked --package scammind-research-prescam python -m prescam_reproduction.cli download-resource --resource-id prescam_demo
```

Inspect-native default chỉ100officialdemo; không full 12k processing. Inspect-local in count/columns,
không rawtext. Download-resource là explicit network acquisition, không modelAPI; source URLs/hashes
trong configs/downloads.yaml, max-size/time/private directory guards. Existinghash mismatch refuse
overwrite. No acceptance/login bypass hoặc automatic upstream script execution.

Upstream snapshots pin PreScam8fcb4a… vàPsyScam0e9f004… trong references/upstream_manifest.json.
Không cập nhật/reset existing snapshot khi chưa kiểm remote/status. No LICENSE→không vendoring.
Raw source ZIP/JSON/CSV ở ignoreddata/artifacts; manifests chỉ metadata. Supplied PDF hash khác
conferencePDF, version ghi paper.yaml; không trộn author results giữa hai phiên bản.

## Exact experimental gaps

Task1 paper80/20 by ID/no validation, source train pair/test all, k1, scammed-only. Local sorted-ID
Python split không đảm bảo đúng source sklearn/set-order split; original IDs cần lấy riêng. Neural
seeds/hardware trong v1 chưa đủ; source seed42 không chứng minh actual runs deterministic qua GPU.
Boundary source8:1:1 không thay Task1 protocol. Full curated cohort/boundary labels/checkpoints/
human annotations chưa có; public supplementcount mismatch cần giải thích trước benchmark.

Future authorized run lưu source commit, asset hashes, cohort/filter/splits, model/checkpoint/runtime,
promptversions, normalization, invalid policy, thresholdcalibration, judge/human protocol và budget.
Our results phải tách results/reported; runtime/mock/locally measured không tự là locally reproduced.
Hiện không local scientific performance result hoặc successful reproduction claim.
