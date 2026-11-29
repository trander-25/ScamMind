# Experimental setup và model scaffolding

Nguồn primary v1:§6/H.1/H.2 pp.7–8,21–25. Models/configs là reference, không actual run results.
Parameters đã lưu ở [models.yaml](../configs/models.yaml),[llm_reference.yaml](../configs/llm_reference.yaml),
[benchmark.yaml](../configs/benchmark.yaml). Không tự điền paper seeds/hardware/weights versions.

## Task1 dataset protocol

Paper:80/20 train/test by Scam ID, no separate validation; best epoch theo lowest training loss,
gradient clipping1.0. Code bổ sung seed42, min_rounds3, scammed_only=true, pair sampling cho train,
all prefixes cho test, positive_last_k1. Với N engagement entries, t=1..N−1; positive iff t≥N−k.
Input source formatter có category, initial_contact và observed scammer/victim summaries;
không narrative đầy đủ, outcome, scammed hoặc future actions. Total rounds chỉ evaluation metadata.

Đây là label/index convention của source. Formal paper định nghĩa theo utterance/Termination,
trong khi data.py dùng engagement-entry indices và end-of-engagement proxy. Không giả offset
đã tương đương hoàn toàn với live chat turn. Code split từ set(ID) rồi sklearn; local sort IDs và
Python seeded shuffle để reproducible ordering. Không exact same split nếu thiếu original manifest.

## Baselines và published parameters

| Model | Encoding/architecture | Training parameters |
| --- | --- | --- |
| Position-only LR |StandardScaler +round_index |C1, max_iter1000 from code; no tuning |
| TF-IDF LR |50,000features, ngrams1–2, sublinearTF |C1, max_iter1000 |
| MLP-TF-IDF |10,000features; hidden512/256, dropout.3 |AdamW1e−3,15epochs, batch64 |
| MLP-Embedding |vocab20k, maxlen256, embedding128, masked mean, hidden512/256 |15epochs, batch64, lr1e−3, dropout.3 |
| BiLSTM |2bidirectional layers, hidden256/direction |25epochs, batch128, lr1e−3; embed128/dropout.3 from source |
| Transformer |2layers, d_model128,4heads, FF512, dropout.1 |25epochs, batch128, lr1e−3 |
| Hierarchical |Frozen all-MiniLM-L6-v2 per round→2-layer Transformer, d_model384,4heads, FF256, dropout.1 |15epochs, batch32, lr1e−3 |
| BERT/RoBERTa |bert-base-uncased/roberta-base, CLS+classification head, maxlen512 |AdamW2e−5, weightdecay.01, batch16,5epochs |

Neural defaults paper:BCELoss, AdamW, weightdecay.01, cosine warmup. Source warmup=max(1, steps//10)
và checkpoint lowest train loss. Factory/scaffold không chạy trong nhiệm vụ này. Word vocabulary,
TF-IDF fitting, prepared tensor batches và trained backends là caller responsibilities; hierarchical
factory nhận precomputed round embeddings, không tự tải sentence encoder. BERT/RoBERTa factory
chỉ nhận local checkpoint với local_files_only=True. Generic tensor trainer dành binary probability
modules, không một complete HF Trainer pipeline. Future GPU/runtime compatibility chưa verify.

Classical train_classical có executable fit function nhưng chưa được gọi. TerminationModelAdapter
hỗ trợ các method IDs qua injected trained ProbabilityBackend; adapter không tự tạo trained model.
Không đánh neural factory/interface là đã reproduce benchmark. Hardware thực tế paper v1 NOT_REPORTED;
code cuda→CPU fallback không phải hardware measurement.

## LLM reference settings

Extraction:GPT-4o-mini; structuralization/reflection:MiniMax-2.5; boundary labels/judge:GPT-4o-mini.
Task1 zero-shot temp0, source OpenRouter, max_tokens100; paper không cho immutable API snapshots.
Main text nhắc DeepSeekV3 nhưng Table 1/codeV3.2. Exact IDs của source được lưu riêng khỏi display names.
Task2 original generation settings/prompts không import vào runtime; default model là fake fixture ID.

## Dynamic boundary và Task2

Boundary source config dùng roberta-base, maxlen512,10epochs, batch32/eval64, lr2e−5, weightdecay.01,
warmup100, seed42, class weights; source README8:1:1 splits, include_victim=false. Đây khác Task1
80/20, no-validation profile, không gộp hai protocols. Paper report epoch10 accuracy.884, F1.934, AUC.881;
selected threshold.9 có precision.944, recall.849, F1.894, triggered76.5% trong v1Table9.

Original Task2:Unlimited nhận prefix, Limited thêm gold remaining-action count. Gold continuation
chỉ future scammer actions, có thể nhiều lượt. Local chỉ evaluate saved actions và defensive
hypotheses; không gọi continuation generator. Order-insensitive judge không kiểm temporal sequence.

## Quality-control protocol và chưa chạy

200 randomly selected pre/post structures, three independent PhD reviewers, blind A/B,4dimensions
0–2, total8, plushead-to-head preference. Judge review100cases/199actions. Missing raw ratings,
sampling/assignment seeds, original full split/checkpoints ngăn exact reconstruction.

Hiện chỉ có mock/unit verification; không training, full processing, liveLLM/judge/human study hoặc
performance benchmark. Nếu cải thiện bằng validation/calibration split phải tạo **EXTENSION profile**,
không sửa paper profile âm thầm. Threshold.9 chưa calibrated cho thanh toán Việt Nam.
