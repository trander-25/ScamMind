# Optional training workflow

Status **PARTIALLY_REPRODUCED / BLOCKED execution**. Entry point hiện có:

```powershell
uv run --locked --package scammind-research-scriptmind python -m scriptmind_reproduction.cli training-dry-run
```

TrainingConfiguration đọc [training.yaml](../configs/training.yaml), validate method/optimizer,
positive parameters, optional missing fields và xuất blocker list. Không import Torch/Transformers,
không download weights/dataset, không instantiate trainer hoặc ghi checkpoint. Khi đủ fields,
status chỉ PLAN_VALIDATED_NOT_EXECUTED; không có training backend được giấu sau dry-run.

| Parameter | Paper §3.3 p.15 | Public code/README | Current policy |
| --- | --- | --- | --- |
| Method |QLoRA|BitsAndBytes4bit+PEFT|Paper config recorded |
| Optimizer |Paged AdamW|config-driven, README adamw_torch|Không trộn example và paper |
| LR/epochs |1e−4/5|README example1e−4/3|Use5 for paper reference |
| Targets |attention+feed-forward|q_proj, k_proj, v_proj, o_proj|Actual exact modules unknown |
| Rank/alpha/dropout |NOT_REPORTED|README example8/16/.05|null, NOT actual run proof |
| Batch/accumulation |NOT_REPORTED|README example2/4|null |
| Sequence length/seed |NOT_REPORTED|No explicit recovered settings|na/null |
| Model path/version |Display names Table 2|external settings needed|model_id null;no substitution |
| Hardware/time |2×A10080GB/~30h|No run manifest|reported metadata only |

Required actual `settings.yaml` không có trong snapshot; wandb logging/name fields trong code
không đầy đủ trong README. Training source sẽ access HuggingFace/wandb và model download khi chạy;
đã inspect nhưng chưa execute hoặc copy vì upstream no LICENSE. Local loader là dataset interface,
giữ private raw không logged; không có original full split để xác nhận training format/order.

`configs/training-requirements.txt` là declaration cho future isolated optional training environment
(Torch/Transformers/PEFT/datasets/accelerate/bitsandbytes), không cài mặc định, chưa khóa versions/
GPU compatibility. Main uv.lock chỉ core + optional statistics. Không tuyên bố stack training tested.

Tiếp tục hợp lệ: xác minh code/data/model rights; lấy actual settings và authorized splits; kiểm
case-level leakage/tokenization/chattemplate; chọn explicit versions thay vì guessed originals;
ghi ADR cho sai khác; compatibility/dry-run trong isolatedenv; chỉ sau yêu cầu riêng mới implement
training execution. Kiểm log/wandb/offline mode trước dữ liệu nhạy cảm. Không phát hành specialized
weights; code/data không được mặc nhiên cấp quyền competition/commercial. No training performed.
