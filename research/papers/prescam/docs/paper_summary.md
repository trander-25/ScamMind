# Phân tích paper PreScam

Primary: Sun et al., arXiv:2605.12243v1, 12 May 2026, 25 trang; printed page = PDF page.
Authors: Weixiang Sun, Shang Ma, Yiyang Li, Tianyi Ma, Zehong Wang, Colby Nelson, Xusheng Xiao,
Yanfang Ye. Hai tác giả đầu equal contribution. Publication hiện là COLM 2026; reproduction
profile vẫn pin supplied v1. [Version/source mapping](source_mapping.md) giải thích nguồn mới.

## Abstract và Introduction — pp.1–2

Conversational scam diễn ra qua nhiều tương tác: người nghe dần nhận được các yêu cầu và lý do
khác nhau, trong khi dấu hiệu đáng ngờ ở một câu riêng lẻ có thể mơ hồ. Paper chuyển trọng tâm từ
static scam classification sang progression modeling: model có hiểu diễn tiến và nhận ra thời
điểm gần kết thúc không? Đầu ra trôi chảy không chứng minh hiểu được cấu trúc đó.

Tác giả xây benchmark từ real victim reports, không coi hội thoại LLM tự dựng là dữ liệu thực địa.
Tuy nhiên đây vẫn là **retrospective narratives**, được LLM chuyển thành lượt/actions: không thể
đồng nhất chúng với nguyên văn transcript theo thời gian thực. Benchmark hai tasks đo proximity
và action forecasting, không đo tỷ lệ ngăn mất tiền hoặc hiệu quả một app thanh toán.

## Related Work — §2, pp.2–3

Paper phân biệt detection trên website/email/SMS/telephony/transactions với behavioral analysis
về susceptibility và persuasion. Các dataset conversational trước dùng synthetic dialogue hoặc
engagement/honeypots, mỗi nguồn có bias và giới hạn riêng. CSA, Cyber/Social Engineering Kill Chain,
MITRE ATT&CK và PsyScam cung cấp nền tảng tổ chức hành vi. Paper không đề xuất multi-agent fraud
engine, RAG hay knowledge graph trong runtime PreScam.

## Preliminary và Scam Kill Chain — §3, pp.3–4

Với conversation C=(u1,…, uT), một PT action a_t=(p_t, u_t) kết hợp psychological technique với
utterance thực hiện technique. Ba phase theo thứ tự: **Initial Contact → Engagement → Termination**;
C là concatenation của các phase không chồng lấn. Engagement có scammer actions, victim responses
và PT labels. Formalism nói một PT/action, nhưng JSON prompt hỗ trợ nhiều PTs trên một round.
Local giữ multi-label như representation được công bố, không tự ép single-label.

Termination bao gồm quyết định/yêu cầu cuối hoặc kết thúc do nhận ra deception; không mặc định
mọi trường hợp đều mất tiền. Một PT cũng có thể xuất hiện trong tương tác hợp lệ, nên presence
không là bằng chứng chắc chắn scam. Với benign/missing context, local cho empty/unknown.

## Dataset — §4, pp.4–5, Figures 1–2

Tác giả thu 177,989 BBB reports từ February 2024 đến November 2025. GPT-4o-mini lọc được 25,402
multi-round candidates; bỏ case thiếu số lượt cần thiết còn 13,007; structuralization/postprocessing
cho final reported 11,573 instances, 20 categories. Employment chiếm 31.6%, Phishing 12.3%.
Figure 1 minh họa raw narrative sang stages; Figure 2 phân biệt action có source support/PT với
action không có PT. Null-PT actions không được giữ thành independent engagement round.

MiniMax-2.5 tạo structure; reflection kiểm lại với original report. Phương pháp cần giữ exact
verbatim spans, role separation và chronology, không viết thêm các lượt bị thiếu. Human QC lấy
200 samples, ba PhD-level reviewers, bốn dimensions 0–2, tổng tối đa 8. Mean pre/post là
7.10→7.37, delta .27; không có cơ sở nói từng record đều tốt hơn sau reflection.

## Task formulation — §5, pp.6–7

### Real-time Termination Prediction

Input là observed prefix C≤t; output score trong [0,1] phản ánh gần Termination. Đây là task trong
scam-related context, không calibrated probability một giao dịch là scam hoặc sẽ mất tiền.
Supervised encoders học từ prefixes; zero-shot LLM trả numeric score. V1 gọi AUC là area under
risk trajectory nhưng cũng thảo luận ROC-AUC/class imbalance; pinned code tính binary ROC-AUC.
Local chọn source-resolved ROC-AUC, tách khỏi trajectory area/monotonicity metrics.

AUPR là average precision. Alert Time chọn method-specific threshold có FPR≤10% trên test rồi
tính thời điểm first crossing trước termination. Test-set threshold là reproduction convention,
không deployment calibration; phải báo achieved FPR, missed/nonfiring cases và invalid outputs.

### Scammer Action Prediction

Boundary không cố định: GPT-4o-mini gắn prefix labels, RoBERTa học boundary với threshold .9.
Target là **toàn bộ future scammer actions sau boundary**, không chỉ một câu tiếp theo. Unlimited
không biết số actions còn lại; Limited được cấp gold remaining-action count. Thông tin này không
có sẵn trong deployment bình thường.

Action HitRate đo gold content được predictions cover; PT HitRate đo gold PTs được recover;
Precision đảo chiều để kiểm predicted content có gold support. GPT-4o-mini judge hỗ trợ semantic
matching. BERTScore/ROUGE-L là auxiliary similarity, không thay thế structural recovery.
Local chỉ đánh giá saved predictions và tạo defensive hypotheses từ observed evidence; không
implement generative Task2. Sự khác biệt này được ghi EXTENSION, không gọi exact reproduction.

## Evaluation và Results — §6, pp.7–9, Tables 1–2, Figure 3

Task1 dùng same 80/20 split; neural methods gồm MLP-TF-IDF, learned-embedding MLP, BiLSTM,
Transformer, hierarchical encoder và BERT. Paper đề cập weighted loss/resampling nhưng cần đối
chiếu từng source method trước khẳng định weighting giống nhau. BERT đạt AUC83.4%, AP65.6%;
position-only77.6%/53.3%. Các zero-shot LLM thấp hơn position-only về hai ranking metrics.
Grok-4.1-Fast có Alert Time2.03 cao nhất nhưng discrimination kém hơn; không suy sớm hơn là model
tốt nhất trên mọi phương diện.

Task2 Unlimited: Claude Sonnet4.5 Action HitRate79.36%, DeepSeekV3.2 PT HitRate60.43%.
Limited thường có lexical/semantic similarity cao hơn nhưng action/PT recovery thấp hơn. Figure 3
cho category-specific variation, không đủ số để tự digitize thành benchmark chính xác. Toàn bộ
baseline rows/columns được lưu [paper_results](paper_results.md), không chỉ best models.

## Conclusion và Ethics — pp.9–10

Khả năng nhận ra local cues khác với hiểu coherent progression. Tác giả đề nghị benchmark tốt hơn
cho early intervention, không chứng minh đã ngăn thiệt hại thực tế. Dữ liệu và generated outputs
chỉ dùng controlled defensive research; không deception, re-identification hoặc profiling victims.
ScamMind còn cần dữ liệu benign/Việt Nam, calibration và đánh giá protection outcomes riêng.

## Appendix A–C — pp.14–16

A công bố chín PTs: Authority, Phantom Riches, Fear and Intimidation, Liking, Urgency and Scarcity,
Pretext and Trust, Evoking Social Norms, Consistency, Social Proof (Table 3). Taxonomy local giữ
English names, thêm stable IDs/Vietnamese descriptions có provenance; mapping PsyScam riêng.

B mô tả bảy nhóm thông tin instance: category, narrative, initial contact, engagement, termination,
scammed, reason. Số rounds3–15, mean3.87; narrative mean274.7 words, median208, max10,266.
Figures4–5 cho length distribution/category PT patterns. Không coi raw narrative length là reliable
multi-round filter. C minh họa single-round narrative, category mismatch và cực ít thông tin;
không sao chép những báo cáo nhạy cảm vào fixture/documentation.

## Appendix D — pp.16–18

Blind paired design random pre/post vào A/B trước khi reviewers xem; absolute 0–2 scores và
head-to-head preference tách nhau. R1/R2/R3 post-win53%/37%/38.5%, tie20%/32%/39.5%;
average cải thiện không đảm bảo win từng sample. Không có raw ratings/seed để tái tính study.

Judge validation:100 cases,199 actions, agreement.920, Kappa.774;86/100 full-case agreement,
mean absolute case-AHit difference.081. Table 8 confusion counts145/6/10/38 cho thấy cần ghi rõ
precision/recall orientation: các values .935/.960 phù hợp original-as-reference/reviewer-as-prediction.
Không gắn chúng thành judge sensitivity vs human gold mà không giải thích orientation.

## Appendix E–F — pp.18–21

Extractor dùng binary YES/NO cho dialogue hoặc sequential interaction description. Prompt nói
“two lines” nhưng format hiện một RESULT line: local giữ strict meaningful RESULT token, ghi
discrepancy thay vì đoán text khác. F có initial structuralization và reflection, output `outcome`
tương ứng Termination. Victim fields null nếu không có nguồn. Eight review criteria: PT Accuracy,
PT Completeness, Round Granularity, Role Separation, Chronological Order, Coverage, Stage Accuracy,
Verbatim Accuracy. Local prompts là defensive paraphrases, không verbatim original prompts.

## Appendix G–H — pp.21–25

G ở supplied PDF chỉ có heading, không additional rendered examples. H.1 công bố Task1
hyperparameters: TF-IDF50k/1–2grams/sublinear/C1/maxiter1000; MLP hidden512/256, các sequence
architectures và BERT/RoBERTa512tokens, lr2e−5, weightdecay.01, batch16,5epochs. Full values ở configs.
80/20 by Scam ID, no validation; checkpoint chọn lowest training loss, gradient clip1.0.

H.2 giải thích boundary và các judge prompts, order-insensitive coverage. Table 9 threshold .9
precision.944, recall.849, F1.894, triggered76.5%. Overall boundary accuracy.884/F1.934/AUC.881 ở
epoch10 không được coi là cùng operating point với .9. Không làm từ scalar scores thành evidence
chắc chắn scam. [Experiments](experiments.md) lưu source differences và future validation gaps.

## Tài nguyên hiện tại khác paper cohort

Official demo có100 records. Public conference supplement thực tế có 12,237 records; paper báo
11,573. Đây là asset discrepancy chưa giải thích; không tự filter cho khớp. Full release/source
splits/boundary labels/checkpoints chưa đủ để exact reproduction. Xem [dataset](dataset.md).
