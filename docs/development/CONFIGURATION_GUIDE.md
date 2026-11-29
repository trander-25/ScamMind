# Configuration guide

## Cấu hình có thể dùng hiện tại

`configs/models/fake.yaml` được `scripts/offline_smoke.py` đọc UTF-8 bằng `yaml.safe_load`,
sau đó validate bằng `ModelConfiguration.model_validate`. Unknown key bị reject. Không có
include directive, YAML object constructor, string interpolation, dotenv hoặc env override.

```yaml
provider_id: fake
model_id: fake-scripted-v1
temperature: 0.0
max_output_tokens: 256
```

`fake-scripted-v1` là nhãn offline khai báo trong config, không phải model ID vendor. Fake chỉ
lấy scripted response, không áp temperature/token budget như một model thật. Đường dẫn CLI là
cấu hình tường minh, không có provider factory hay model routing ngầm:

```powershell
uv run --locked python scripts/offline_smoke.py --config configs/models/fake.yaml
```

Schema và ràng buộc ở [Data contracts](../architecture/DATA_CONTRACTS.md); nguồn chuẩn nằm trong
Python model. Thiếu required field, numeric value sai hoặc `provider_id` khác fake gây lỗi,
không fallback sang API thật. Default path của script dựa theo vị trí repository; path truyền
qua CLI theo current working directory.

## Các configuration khác

CASE offline có schema/config/manifest riêng trong research/papers/01_case, reuse
ModelConfiguration và safe_load. `configs/paper_reference.yaml` trong paper chỉ là metadata,
`configs/offline.yaml` mới runnable và chỉ nhận fake. Đọc README/config docs của package để sửa;
không nhập CASE options vào shared model configuration hoặc global pipeline config chưa có.

`research/registry.yaml` là catalog metadata, không phải runtime routing. `paper.yaml` trong
template là metadata/trạng thái. `configs/pipelines` và `configs/experiments` chưa có executable
schema vì chưa có pipeline. Không viết loader generic cho các schema chưa hiểu.

## Mở rộng và reproducibility

Thêm key phải có semantics, default hoặc required rule rõ, validation, docs và test. Adapter
thật sẽ chịu vendor-specific validation và secret injection; secrets phải đến từ môi trường
hoặc secret store, không commit vào YAML/.env.example. Chưa có secret loader trong Phase 0.
Experiment tương lai phải lưu resolved config snapshot và checksum; không chỉ lưu một path
có thể thay đổi. Xem [reproducibility policy](../research/REPRODUCIBILITY_POLICY.md).
