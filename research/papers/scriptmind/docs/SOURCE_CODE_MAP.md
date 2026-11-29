# Official source code map

Đã đọc cả7files (README+6Python) ở main commit
`9c8e860e7f447a1b521700c03204153222ba689b`. URL, commitdate, hash, size từngfile:
[repository manifest](../upstream/repository_manifest.yaml). Snapshotignored ở
`artifacts/upstream/scriptmind`, không sửa/execute/copy vào package vì không LICENSE rõ.

| Original File | Responsibility | Inputs | Outputs | Dependencies | Local Implementation |
| --- | --- | --- | --- | --- | --- |
| Evaluate_ProprietaryLLMs.py |build_prompt vàrun_gpt/run_gemini/run_claude |JSON testrecords, credentials/vendorselection |CSV context/metadata/rawoutput;conv_id không giữ |OpenAI, GoogleGenerativeAI, Anthropic, pandas, tqdm, time |inference.py + shared provider injection;fake only |
| refine_llm_outputs.py |Normalize raw model JSON/loose text và target |Raw CSV/string fields |Refined columns, label, next, rationale |pandas, json, re, ast |normalization.py strict parser + datasets.py typedGT |
| llm_auto_eval.py |Semantic judge từng next/rationale |Predicted/reference fields |Float scores/CSV |OpenAI, pandas;clientatimport |evaluation.ProviderJudge, parse_judge_score, aggregate_scores |
| scriptmind/dataset.py |JSON→DataFrame→HF Dataset;conversation column mapping |Configured dataset paths |Dataset text records |json, pandas, datasets |datasets.load_split and InstructionSample |
| scriptmind/trainer.py |4-bit model, LoRA, TrainingArguments, Trainer |External settings + dataset |Training/checkpoints |torch, transformers, peft |training config/dry-run;execution deferred |
| train_scriptmind.py |Readsettings, environment/run setup, loadtrain/dev, train |settings.yaml absent;modeldata paths |Model artifacts/logging |torch, yaml, wandb, trainer |CLI training-dry-run;not an executable trainer |
| README.md |Commands, DriveCSIDlink, keyedsample, exampleconfig |Human instructions |Research setup example |Not lockfile/license |README/configs/manifest/docs independent |

## Execution / model invocation flow

Proprietaryevaluation chọn vendor → build_prompt(context) → networkrequest → CSV →
refine outputs → llm_auto_eval real judge. Train entrypoint đọc settings → data loader → model
download/quantization → LoRAadapter → trainer/train/save, wandb setup. Không tự động chạy một
trong hai flow khi inspect. Không full local open-model inference runner/BSA/CSED pipeline.

build_prompt hardcodes instruction labels vishing/non_vishing và domain framing;
settings/path/CLIdefaults cần audit khi chạy ở máy khác, không là portableexperimentmanifest.
GPT/Gemini/Claude temp.2;max512explicit ởGemini/Claude;GPTmax không explicit tương ứng.
Claude retriesHTTP529 withrandom3–8seconds/pacing;retry không là deterministic researchseed.

Refiner ưu tiên JSON, rồi fallback tìm các marker/substrings. Non_vishing phải check trước
vishing nhưng echo/instruction text vẫn có thể bị coi là label. Groundtruth ast.literal_eval,
lỗi có thể ra empty fields. Local tránh fallback suy label vì scientific metric phải thấy invalid.
CSV không giữ conv_id khiến join sai nếu row order đổi; evaluate-saved cần explicitID mapping.

Judge client OpenAI khởi tạo khi import source;gpt-4o-mini, temp0, max10;parsefloat0–1, invalidNone.
Local chỉ gọi injected provider trong async method, không import upstream. Existing source không
cho thấy exactclassificationmetrics/FP denominator, multiple comparison hoặc judge human raw ratings.

## Potential bugs và thiếu nguồn

`pd.DataFrame(data)` trên keyed record object README có thể tạo orientation không chứa
conversationcolumn như loader mong đợi. Đây là **conditional risk**, không chứng minh actual
archive bị lỗi vì chưa lấy full files (nếu list records có thể khác). Local hỗ trợ cả hai shapes.
README example thiếu một số fields code dùng cho wandb/logging;actual settingskhông có.
Trainer LoRAtargets q/k/v/o-only khác attention+feed-forward trong paper. README3epochs/
adamw_torch không đúng paper5/PagedAdamW;sample config không phải run config.

No LICENSE, requirements/pins, weights, settings.yaml, split/preprocessingmanifest hoặc complete
dataset trong snapshot. API credentials/model downloads/telemetry sideeffects cần permission data
review trước futureexecution. Không khẳng định toàn bộ original code đã reproducible chỉ vì clone được.
