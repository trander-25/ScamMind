# Paper/source/version comparison

Source files/hashes trong [upstream manifest](../references/upstream_manifest.json). Snapshots giữ
read-only, không execute upstream hoặc vendor code; hai repos không có LICENSE file. Local code là
independent implementation với shared neutral interfaces của workspace.

| Original source | Responsibility / input→output | Local mapping / observations |
| --- | --- | --- |
| PreScam rt_detect/data.py |Native JSON→prefixes, case split, flattened text |prefixes.py; sorted-ID split is explicit deviation |
| rt_detect/metrics.py |Scored prefixes→ROC/AP/AT |evaluation.py; invalid cases retained in local coverage denominator |
| methods/position.py, tfidf.py |Scalar/text→LR scores |models.train_classical, ClassicalBackend; not fitted |
| methods/mlp/lstm/transformer/hierarchical/bert.py |Train/score neural methods |neural.py factories/scaffold; prepared inputs/backends/runtime validation incomplete |
| methods/_common.py |Tokenizer, BCELoss, AdamW, warmup, best-train-loss loop |Reference configs + optional trainer scaffold; no hidden model loading |
| methods/llm.py |OpenRouter risk scoring, regex/clamped fallback |JsonProvider/ProviderTerminationScorer; strict JSON, no clamp/guessed score |
| realtime_detection.py/run_k_ablation.py |Composition, split, train/method runs/reports |CLI offline/demo/dry-run only; no upstream execution |
| action_prediction/dataset.py, train.py, config.yaml |Boundary labels→RoBERTa prefix classifier |BoundaryScoreBackend/DynamicBoundary; actual labels/checkpoints absent |
| action_prediction/baselines/run_baselines.py |Boundary + future generation + evaluation |Generation excluded; defensive_forecast is EXTENSION |
| action_prediction/evaluate_generation.py |Directional semantic hits/PT extraction |StoredActionCase/JudgeVerdict/mock judge and offline metrics |
| baselines/eval_metrics.py |Concatenated action BERTScore/ROUGE-L |SavedBERTScore/optional ROUGE adapter; not measured locally |
| PsyScam PTClassification.py |PT dictionaries→multilabel RoBERTa train |Schema/label adapter only; not run |
| PsyScam inferencePT.py |Checkpoint→sigmoid PT probabilities |Reference only; no public checkpoint acquired |
| PsyScam LLMExtractor.py |API-assisted PT annotations |Related data analysis; no script/model/API execution |

## Discrepancies có tác động implementation

1. Native demo dùng scam_type/description; task composite dùng scam_category/original_narrative.
   Explicit adapter, không sửa raw fields hoặc giả schema chưa công bố.
2. Public supplement có 12,237 records, paper11,573; exact cohort/splits unverified. Demo100 và
   supplemental artifact không được coi là identical original evaluation data.
3. V1 §5.1 AUC trajectory wording khác code binary ROC-AUC. Source-resolved profile ghi rõ choice.
4. Formal utterance/Termination khác source engagement-index proxy, label at N−1, AT=N−t. Không
   cộng/trừ offset âm thầm để khớp intuition; need author clarification for live-turn interpretation.
5. Task1 no-validation 80/20 khác boundary 8:1:1; threshold.9 F1.894 khác overall boundaryF1.934.
6. Source train pair/test all/scammed-only, seed42 bổ sung chi tiết paper chưa ghi đủ. Source set
   iteration ảnh hưởng deterministic split; actual IDs cần manifest riêng.
7. Original judge counts imply reviewer-vs-original precision/recall orientation; records giữ labels,
   không gọi original-as-human GT nếu chưa chứng minh. Order-insensitive matching không temporal test.
8. PsyScam process_pts iterates a comma-string character-by-character, nguy cơ làm sai multi-character
   `sp`; file còn đọc undefined dataset_file trước argparse. Requirements thiếu một số imports
   (datasets/iterstrat). map function dùng eval trên annotation strings. Local dùng literal_eval,
   explicit full-name mapping; không chạy/patch snapshot để che lỗi.
9. PsyScam Reciprocity hẹp hơn Evoking Social Norms; mapping không equivalence hoặc inverse universal.
10. Upstream may initialize API clients/import Torch/load external weights, write raw outputs/checkpoints;
    local default không thực hiện các side effects này. Source scripts được inspect trước execution.

## Conference version

Publication đã xác minh tại COLM2026. Conference28pages thêm pilot/ablation và AppendixI;
boundary sweep v1Table9→finalTable11, H.2→H.3. Primary tables1–9 ở package vẫn là **v1**.
Final source được giữ hash/reference riêng, không trộn thêm rows vào author-v1 archives.
Supplement content/count không tự xác nhận đúng cohort chỉ vì publisher link public.

Final Table 10 còn có narrative nói BERT đứng đầu AUC ở mọi k, nhưng hàng k=3 ghi BERT64.9,
thấp hơn TF-IDF67.6 và một số methods khác. Archive giữ nguyên numerical rows và ghi inconsistency;
không sửa numbers hoặc dùng prose đó thành kết luận đã xác minh.
