# Phân tích SCRIPTMIND — bản EACL 2026 final

Nguồn chính: [PDF chính thức](https://aclanthology.org/2026.eacl-industry.2.pdf),
Heedou Kim, Changsik Kim, Sanghwa Shin, Jaewoo Kang, proceedings pp.11–38 (28 trang).
Số trang bên dưới là số **in trên paper**; trang PDF = trang in − 10. Bản người dùng cung cấp
có SHA-256 trùng PDF publisher; arXiv HTML chỉ hỗ trợ đọc/transcription. Xem [references](../references/README.md).

## Abstract và Introduction — pp.11–12

Tác giả nghiên cứu social engineering scam mà dấu hiệu nguy hiểm hình thành dần qua hội thoại.
Một bộ phân loại chỉ nói “scam” bỏ qua việc người nghe đang tin ai, tại sao hành vi tiếp theo
đáng ngờ, và lúc nào cảnh báo có thể giúp họ nhìn lại tình huống. SCRIPTMIND kết hợp Crime Script
Inference Task (CSIT) với Cognitive Simulation-based Evaluation (CSED). Mục tiêu có hai tầng:
hiểu tiến trình/ý đồ của scammer, rồi kiểm tra hỗ trợ nhận thức trong mô phỏng có người tham gia.
Đây không phải kiến trúc multi-agent, RAG hoặc fraud engine thanh toán.

Abstract nêu vượt GPT-4o khoảng 13% về hiệu quả tổng thể. Paper không cung cấp công thức tổng hợp
đủ tái tính con số đó. Accuracy mô hình EEVE fine-tuned là .98, GPT-4o zero-shot .90, chênh
**.08**, không phải 13 percentage points. Không có đo giảm tổn thất tài chính.

## Related Work — pp.12–13

Các hướng được đối chiếu gồm scam detection từ hội thoại, Crime Script Analysis/Behavior Sequence
Analysis và hỗ trợ quyết định của con người. Crime script cung cấp cấu trúc hành vi có mục đích;
khác blacklist từ khóa vì cùng một câu có thể có nghĩa khác khi đặt trong chuỗi trước đó.
Tác giả dùng cách biểu diễn có hệ thống gợi liên hệ MITRE ATT&CK để tổ chức hành vi, không chứng
minh taxonomy cyber-security đó chuyển nguyên vẹn thành taxonomy thanh toán. QLoRA là cách
fine-tune tiết kiệm tài nguyên; LLM-as-a-Judge được dùng cho output mở và đối chiếu với chuyên gia.
Các tài liệu trực tiếp được ghi trong references, không giả định đã có lại toàn bộ dữ liệu gốc.

## Research problem và Methodology — §3, pp.13–15; Figure 2

### CSIT (§3.1)

Input (X=\{S, C\}): scenario khả nghi S và conversation context C. Output gồm nhãn (y_a),
next utterance (U_{t+1}) và intent inference (y_i). Bài toán đòi hỏi cả phán đoán lẫn lý giải
hướng phát triển hội thoại. Trong Table 8, nhãn `scam` đi kèm `next_utterance`, `rationale`;
nhãn `non_scam` chỉ trả label. Ground truth benign ở Table 7 vẫn có thể có rationale, nên
không dùng cùng một validator cho target dataset và prediction.

Ví dụ tái hiện trung tính: một record kiểm thử có context “Neutral context”, label `scam`,
continuation “Neutral continuation”, rationale “Structural reference”. Record này chỉ kiểm
contract ba trường; không minh họa chiến thuật lừa đảo và không là dữ liệu tác giả.

### Data construction (§3.2; Table 1, Appendix B)

Nguồn là 571 vụ giả danh công tố viên Hàn Quốc, 2015–2019, 48,229 utterances. Từ 23,771
initial scammer utterances, chuyên gia chọn và gắn ý đồ để xây SBS: một utterance được chọn
ứng với một intent. CSID có 22,712 instances cân bằng; Table 1 công bố 11,356 benign, phần scam
11,356 suy ra từ cân bằng và tổng. Đây là số liệu paper, không phải kết quả đếm local.
Full CSID không truy cập được trong phiên này; không biết số mẫu từng split hoặc case leakage.
Ba English sample files của Law&Order có format khác CSID và không thể thay thế SBS aligned data.

### Model training (§3.3)

Paper fine-tune các open models bằng QLoRA, Paged AdamW, learning rate 1e−4, 5 epochs,
adapter ở attention và feed-forward; 2×A100 80GB, khoảng 30 giờ được báo cáo. Rank, alpha,
dropout, batch, accumulation, sequence length, seed và exact target modules của run thực tế
chưa được công bố đủ. Code chỉ target q/k/v/o projections; README example còn dùng 3 epochs
và adamw_torch. Cần giữ ba nguồn cấu hình riêng, không trộn example thành original experiment.

### CSED (§3.4)

Tác giả đặt câu hỏi liệu hỗ trợ dự đoán tiến trình có tăng suspicion trong những giai đoạn
thuyết phục hay không, so với một cảnh báo và control. 98 người được tuyển gồm 90 main và
8 preliminary; main chia 30 người mỗi nhóm. Đây là mô phỏng theo kịch bản, không thử nghiệm
trong cuộc gọi scam tự nhiên hoặc trước thanh toán thực tế.

## Experiments và Results — §4, p.16; Tables 2–3, Figure 3

Table 2 đánh giá classification (ACC/F1/FP/FN) và hai output mở bằng judge. EEVE-Korean-Instruct-10.8B
fine-tuned đạt .98/.98/.01/.01, next .68, intent .80; GPT-4o zero-shot .90/.91/.10/.00,
next .45, intent .78. Tất cả models/ZS/FT được lưu ở [reported tables](../results/reported/).
Không chỉ giữ model tốt nhất. Midm-2.0-Base rationale giảm .07 sau fine-tune trong Table 16;
không thể kết luận mọi model, mọi tiêu chí đều cải thiện.

Table 3 cho thấy khác biệt omnibus giữa ba nhóm ở stage 4 (p=.039) và 5 (p=.024).
Stage×group interaction p=.031. Một cảnh báo so control không significant (p=.339).
Những kiểm định này không tự chứng minh SCRIPTMIND vượt từng nhóm trong mọi pairwise comparison.
Suspicion giảm ở stage 3 ngay cả với SCRIPTMIND; stage 5 của nhóm này thấp hơn stage 4.

## Discussion, Conclusion, Limitations và Future Work — p.17

Tác giả cho rằng dự báo hành vi và giải thích giúp nhận thức vượt tín hiệu phân loại đơn lẻ.
Phạm vi thực nghiệm hẹp: Korean prosecutor impersonation, text-only reasoning, mô phỏng chủ động,
không kiểm toàn bộ social engineering hay tình huống quốc gia khác. Emotional cues, multimodal
input và tối ưu latency còn là hướng phát triển. Model nhỏ có triển vọng triển khai riêng tư nhưng
paper không chứng minh chạy on-device đúng latency/battery hoặc an toàn production.

## Appendix A: UI and UX Design Result — p.20, Figures 4–6

Concept smartphone gồm consent rõ và có thể thu hồi, transcript, contextual alerts, đối chiếu
predicted-next với điều đang diễn ra, retrospective view và background notification. Vì latency,
người dùng có thể xem lại đoạn trước thay vì kỳ vọng đoán đúng tức thì. Đây là thiết kế hỗ trợ,
không phải app mobile/recording stack đã được triển khai và kiểm chứng thực địa trong repository.
Không hiện thực microphone, call interception, background monitoring hoặc thanh toán.

## Appendix B: Scam Dataset — pp.21–23

Phân biệt raw original conversations, Fraudulent Intent Interpretation, SBS và CSID.
Original có các bên hội thoại và full case; FII liên kết các phần hội thoại với một danh sách ý đồ;
SBS cần xác minh alignment một-một, speaker và thứ tự theo case. Không thể suy từ một danh sách
intent rằng từng dòng text đã có alignment. B.4 trình bày partial context và targets. Table 6
có cách đánh số khác Appendix E.5; profile local chọn E.5 có version, giữ discrepancy trong docs.
Table 8 là instruction output, không phải JSON Schema công bố hoàn chỉnh.

## Appendix C: Behavior Sequence Analysis — pp.24–25

Hai expert profilers có Cohen’s Kappa .91. Với transition đã quan sát, paper viết
SR=(Observed−Predicted)/SD(prediction error), 251 transitions SR≥2, 28 transitions SR≥20,
max74.19. Không có đủ estimator expected frequency và error variance để tái tạo đúng ma trận SR.
Local có hàm nhận SD từ caller; independence/Pearson report là profile giả định riêng.
Table 9 còn có ID format khác và cặp transition lặp với counts khác; archive giữ nguyên,
không tự gộp hoặc huấn luyện từ chúng. Không tạo generator chuỗi scam từ bảng này.

## Appendix D: Model Selection — p.25, Table 10

Model nhỏ nhắm on-device, cỡ trung nhắm mạng nội bộ an toàn, commercial models làm baseline.
Tradeoff không chỉ quality: compute, privacy, latency và quyền dùng dữ liệu đều quan trọng.
Table 10 có chuỗi model “Clade-10B-Instruct” khó đối chiếu; giữ annotation unverified,
không âm thầm sửa bằng model mình đoán. Exact production identifier/availability không được suy ra
từ tên họ model. [Models config](../configs/models.yaml) tách paper names khỏi IDs trong source.

## Appendix E: Cognitive Evaluation Settings — pp.26–31

RQ1 khảo sát suspicion/emotions theo diễn biến; RQ2 single-warning so control; RQ3 SCRIPTMIND
so các điều kiện khác. 5 stages với 40 utterances (4–12/stage), text và audio, tablet/headphones
trong cùng conference room. Người tham gia được thông báo cuộc gọi có thể thật hoặc scam,
nên baseline vigilance khác môi trường tự nhiên. Age bands 20–29,30–39,40–49,50–59; random
assignment sau sàng lọc có phân tầng tuổi. Loại người tham gia survey tương tự trong 6 tháng
và một số nhóm nghề liên quan. G*Power gợi ý 34/group nhưng actual30; bootstrap robustness
được nêu nhưng không công bố cấu hình đủ chạy lại.

Control không alerts; single-warning có visual alert stage4 khi liên quan financial info.
SCRIPTMIND có mỗi-stage prediction, visual alert, police logo và sound. Predictions được **chọn
trước là chính xác**. Hiệu ứng không tách riêng text prediction khỏi authority cue/audio hoặc
ước lượng tác hại khi model sai. Suspicion Q1:1–3 thiên investigator,4 uncertain,5–7 scammer;
importance/relevance/anxiety là 1–7. Không trộn thang đo này với score judge0–1.
E.5 mô tả 44 intent headings trong 5 scenario groups (3/7/15/8/11), chỉ lưu taxonomy mô tả,
không chép hội thoại giả danh. JAMOVI, alpha .05, t-test, ANOVA và GG correction khi cần.

## Appendix F: Ethical Considerations — p.32

Tác giả dùng anonymized text, không original audio; actors dựng audio để thí nghiệm.
Models chạy trong closed police network và specialized weights không phát hành. IRB
P01-202408-01-045; tuyển Aug26–Sep6,2024; consent ký, survey anonymous, 30–40 phút.
Những safeguards/nhận định pháp lý của tác giả không tự chuyển thành chứng nhận pháp lý cho
ScamMind hoặc quyền gửi text lên commercial API. License tài nguyên phải kiểm riêng.

## Appendix G: Fine-tuning Results Analysis — pp.33–35

Table 14: human–LLM Pearson .782–.850, hai chuyên gia, 200 zero-shot và 200 fine-tuned samples;
human ratings1–7 còn auto-judge0–1. Table 15 chú trọng semantic/situational match, không exact
wording. Correlation không chứng minh judge calibrated mọi miền hoặc thay được human.
Table 16 lưu deltas tất cả FT models; Table 17 có qualitative examples để giải thích điểm mạnh/yếu,
không tái phát hành các lời thoại trong tài liệu local. Judge script dùng gpt-4o-mini khác model
được chấm; không được gọi model benchmark là evaluator.

## Appendix H: Cognitive Evaluation Results Analysis — pp.36–38

Table 18/Figure 9 tổng hợp theo stage; Table 19 rmANOVA suspicion F(4,356)=23.20, p<.001,
partial eta²=.207, relevance/anxiety không significant. Table 20 Tukey comparisons cần đọc đúng
stage/sign direction, không suy mọi cặp đều có khác biệt. Table 21/Figure 10: single warning
5.13±1.56 vs control4.73±1.66, t(58)=.96, p=.339, d=.25, CI[-.42,1.22]. Bar heights trong hình
không được dùng thay số Table 21. Table 22/Figure 11 mixed stage effect F(4,348)=23.79, p<.001,
interaction F(8,348)=2.15, p=.031. Table 23 lặp stage-wise descriptives/omnibus Table 3.
Thiếu raw ratings/covariance và correction/bootstrap settings nên chỉ **REPORTED_BY_AUTHORS**.

## Liên hệ implementation

[Architecture](ARCHITECTURE.md), [source map](SOURCE_CODE_MAP.md), [traceability](TRACEABILITY_MATRIX.md)
phân định schema/code chạy được với model/dataset/statistical reconstruction còn blocked.
Không thành phần nào được gọi là exact experimental reproduction chỉ nhờ fixture passed.
