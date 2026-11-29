# Repository structure

## Bối cảnh và quyết định

Repository root chính là `scammind-system/`; không tạo thư mục `scammind/` lồng thêm. Chọn
`src` layout cho các Python packages có code để import phản ánh package đã cài. Explicit uv
members là packages/contracts, packages/llm_providers, research/papers/01_case,
research/papers/scriptmind, research/papers/prescam và research/papers/making_sense_of_scams; không glob
placeholder/template directories. apps/api/web và pipelines/scammind có product code;
shared/capabilities chưa là package.

```text
apps/{api,web,research_lab}/                # API/web implemented; research_lab dự trữ
research/{registry.yaml,templates/paper,papers}/
research/papers/01_case/src/case_reproduction/ # CASE offline research member
research/papers/scriptmind/src/scriptmind_reproduction/ # independent offline research member
research/papers/prescam/src/prescam_reproduction/ # defensive offline research member
research/papers/making_sense_of_scams/src/scam_alignment_reproduction/ # alignment research member
packages/contracts/src/scammind_contracts/  # implemented
packages/llm_providers/src/scammind_llm_providers/ # implemented
packages/{shared,capabilities}/            # chưa có Python package
pipelines/{baselines,experimental,scammind}/
evaluation/{benchmarks,metrics,evaluators,reports}/
data/{raw,processed,synthetic,golden,manifests}/
configs/{models,pipelines,experiments}/
docs/{architecture,development,research,modules,integration,decisions,roadmap}/
tests/                                    # foundation tests
scripts/                                  # smoke, schema export
infra/                                    # native service/proxy templates; host deployment pending
```

## Quyền sở hữu và phụ thuộc

Mỗi thư mục chính và vùng dự trữ có README giải thích mục đích, nội dung được phép và cách mở
rộng. `packages/contracts` không có vendor logic. `research/papers/<paper_id>` sở hữu method
của paper; `pipelines` sở hữu cách kết hợp; `apps` sở hữu transport. `docs/modules` mô tả public
surface hiện có; `docs/architecture` giải thích lý do, không là nơi chứa code.

Tests foundation đặt ở root để kiểm tra xuyên hai packages. Khi có research implementation,
test phương pháp đặt trong paper; root pytest hiện chỉ collect `tests/`, không tự quét toàn bộ
research để tránh vô tình chạy experiment tốn tài nguyên. Xem [testing policy](../development/TESTING_POLICY.md).

## Mở rộng

Thêm pyproject/src khi module có code và ownership rõ. Đăng ký uv member bằng đường dẫn cụ
thể, thêm workspace source và dependency chỉ nơi sử dụng. Các package phải có import root riêng,
ví dụ `research_case`; không import bằng cách sửa `sys.path`. Chi tiết tại
[Adding a module](../development/ADDING_A_MODULE.md). Không commit virtualenv, outputs lớn hoặc secrets.
