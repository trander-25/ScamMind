# Experimental design và evaluation metrics

EXPLICIT P1 §IV.A p3–4: Exp1 nhận47retained conversations ×40 rounds, tính mean trajectory95%CI
từng mức. Tính ρᵢ=Spearman(scoresᵢ, round index) riêng mỗi conversation; two-sided Wilcoxon
H0 medianᵢρᵢ=0 (n47). Đây là temporal association, không detector accuracy. Không gộp1880 rounds
thành independent observations. Đầu pipeline phải cần verified manual request annotations và
explicit parser/encoder/alpha; không có annotations thì dừng với blocker, không tự đoán47 cases.

Executable sequence: native ingestion → annotation/source hash validation → strict cut/merge →
final40 rounds → four trajectories → perround mean/CI + percaseρ → Wilcoxon perlevel → JSON/CSV/
optional plot. Source/config/data/lock hashes và environment nằm trong run record. Number retained
thực tế được báo, không assert47 hoặc filter đến47. Empty cohorts fail. Mean/CI counts rõ ràng.

EXTENSION implementation statistical choices: sample Student-t95%CI của conversation-level
observations; n<2 CI=null; missing observations không impute. SciPy Spearman average ties,
constant inputρ=null; Wilcoxon method auto, zero_method wilcox, two-sided; allzero differences
cho statistic0/p1; insufficient data reason. Không exact-match unavailable originalp.

## Experiment 2 và ablation

EXPLICIT P1 §IV.B p4–6:30nativeEnglish,19male11female,10scam+10non-scam,20 rounds/trial,
fiveconditions equally frequent/person, dialogue order randomized/counterbalanced. Không công bố
schedule hoặc stimuli; future assignment helper dùng seeded shuffle/Latin rotation **EXTENSION**,
không original randomization. Mỗi dialogue được đọc prefix-only. Final decision có thể sớm;
confidence rating mỗi exposed round1–10, 1=insufficient information,10=sufficient. Không tự thêm
ratings cho rounds chưa exposed hoặc dùng later-round info cho hint hiện tại.

| Metric | Standard definition / input | Protocol và giới hạn |
| --- | --- | --- |
| Precision | TP/(TP+FP), scam positive | Human final judgments; undefined denominator→null |
| Recall | TP/(TP+FN) | Cần true scam labels; không đo từ scam-only hints |
| F1 | 2TP/(2TP+FP+FN) | Harmonic summary; ties/discreteness ảnh hưởng power |
| Confidence trajectory | mean rating theo round, aggregate per participant trước | Information sufficiency; không correctness/probability |
| 95%CI | implementation Student-t across participants/conversations | Original estimator UNDISCLOSED; exploratory normality caveat |
| Friedman | paired repeated-measures omnibus across5 conditions | Complete identical participant IDs; n>=3; ties/allidentical explicit |
| Paired Wilcoxon | signed within-participant differences | Posthoc pairs2sided; report rawp và Holm-adjustedp separately |
| Ablation | Hint2/3/4 vs Hint0/1 | Human decisions/confidence, không autonomous classification |

P/R/F1 công thức tiêu chuẩn trong code, không tác giả công bố một rubric độc quyền. Paper tests
tính per-participant per-condition trước Friedman/Wilcoxon (n30). Aggregate TableI chỉ lưu nguyên
số liệu; exact micro/macro presentation chưa rõ. Confidence aggregation exact chưa công bố:
bản này cho average observed ratings within trial rồi average trials per participant/condition;
early stopping làm censoring, cần sensitivity study trước inference. Reports giữ per-round counts.
Holm correction implementation extension, không suy ra paper dùng correction đó.

Study contract: pseudonymous participant/trial IDs, condition0–4, truth/finaljudgment boolean,
tuple ordered unique confidence(round,rating); final_round1..20; ratings không vượt finalround.
Mỗi participant-condition và stimulus assignment phải được audit; helper không tuyển người,
không UI original, không consent substitute. Không chạy study hoặc LLM simulated participants.
Original confidence raw data, non-scam provenance, raw judgments và significance test outputs
chưa có. Experiment2 evaluator sẵn cho records đúng schema, không đồng nghĩa có validstudydata.

## Run provenance

Mỗi ExperimentResult lưu run ID, source/version/hash, dataset/source hashes, config snapshot/hash,
model IDs/revisions, Python/platform, uv.lock hash, Git HEAD nếu có và dirty state, UTC timestamp,
result_kind (synthetic_verification/experimental), metrics và limitations. Hiện repository chưa có
Git commit nên git_commit=null, không tự tạo revision. JSON/table/plots độc lập reported archive.
Không chạy full benchmark, model downloads, API, training hoặc research result estimation ở task này.
