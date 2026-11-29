# Models và parameters

ORIGINAL_PAPER Table 2 p.16, Table 10 p.25,§3.3 p.15. Machine-readable
[models.yaml](../configs/models.yaml) giữ tất cả names, baseline references và code generation settings.
Không tải weights hoặc xác minh current model availability; không tự thay model.

Open models Table 2: Llama-3.2-1B-Instruct, EXAONE-3.5-2.4B-Instruct, Midm-2.0-Mini-Instruct,
Llama-3.1-8B-Instruct, SOLAR-10.7B-Instruct, EEVE-Korean-Instruct-10.8B,
EXAONE-3.0-7.8B-Instruct và Midm-2.0-Base-Instruct. Ba commercial baselines:
chatgpt-4o-latest, gemini-2.0-flash, claude-3-5-haiku. Không suy model repo path/version từ tên display.

Lý do: cỡ nhỏ nhắm on-device/cost/privacy, cỡ7–11B cho secure intranet; commercial baselines
để so reasoning. Đây là deployment consideration chứ không measured production latency,
memory, battery, real-time mobile feasibility. Table 10 “Clade-10B-Instruct” còn unverified.

ORIGINAL_CODE pinned IDs: chatgpt-4o-latest, gemini-2.0-flash-001,
claude-3-5-haiku-20241022; temp .2. Gemini/Claude max512, GPT max không explicit tương ứng.
Judge gpt-4o-mini, temp0, max10. Không đồng nhất alias chatgpt-4o-latest với immutable GPT-4o
version của run paper; date/model-backend drift cần lưu trong future experiment manifest.

Paper QLoRA: PagedAdamW, lr1e−4,5epochs, attention+feed-forward,2×A10080GB,~30hours.
Rank/alpha/dropout/batch/accumulation/maxlen/seed/exact modules chưa đủ; README example không
thay missing actual settings. [Training](TRAINING.md) mô tả source khác paper và blocker.
Runtime hiện tại model identifier là fixture ID do project chọn, không paper model hoặc fallback.
