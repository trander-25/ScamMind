# Cognitive Simulation-based Evaluation (CSED)

Nguồn: §3.4 p.15, Appendix E pp.26–31, H pp.36–38. Cấu hình được lưu trong
[cognitive_experiment.yaml](../configs/cognitive_experiment.yaml), validate bằng CognitiveProtocol.
Chưa có dữ liệu thô của người tham gia hoặc thí nghiệm thực hiện tại ScamMind.

## Câu hỏi và thiết kế

RQ1 khảo sát suspicion và phản ứng cảm xúc thay đổi thế nào qua các giai đoạn. RQ2 so sánh
single warning với control. RQ3 khảo sát ảnh hưởng của điều kiện SCRIPTMIND so với các điều kiện
còn lại. Không tự tạo preregistered hypotheses hoặc coi mọi so sánh pairwise đã được kiểm định.

98 người được tuyển gồm 90 main và 8 preliminary; main có 30 người mỗi nhóm. Người tham gia
20–59 tuổi, chia bốn age bands. Tác giả phân nhóm ngẫu nhiên có phân tầng tuổi sau screening;
không có thuật toán/seed đủ tái lập. Các tiêu chí loại trừ gồm đã tham gia survey tương tự trong
6 tháng và một số nghề liên quan finance, law enforcement, judiciary, research/marketing/journalism.
G*Power đề xuất 34 người/nhóm nhưng actual là 30. Bootstrap robustness được nêu mà thiếu tham số.

Một kịch bản prosecutor impersonation có 40 utterances chia 5 stages, 4–12 utterances/stage.
Người tham gia xem text và nghe audio trên tablet/headphones trong conference room. Họ biết
cuộc gọi có thể thật hoặc scam, nên vigilance ban đầu khác tình huống tự nhiên.

| Condition | Stimulus |
| --- | --- |
| control | Không alerts |
| single_warning | Visual alert ở stage 4, khi hội thoại liên quan financial information |
| scriptmind | Predictions ở từng stage, visual warnings, police logo và auditory cue |

Predictions trong điều kiện SCRIPTMIND được **chọn trước là chính xác**. Không thể diễn giải đây
là kết quả của live model tùy ý, hoặc tách hiệu ứng text prediction khỏi authority/audio cues.

## Measurement và contracts

Q1 suspicion dùng thang 1–7: 1–3 thiên về investigator, 4 uncertain, 5–7 scammer. Importance,
relevance và anxiety cũng dùng 1–7. Đây khác semantic judge score 0–1 ở Appendix G.

Participant chỉ giữ anonymous ID, condition, age band và main/preliminary cohort. StageMeasurement
giữ stage 1–5 và bốn strict integer ratings 1–7. CognitiveExperiment reject duplicate/unknown IDs
và duplicate stage. Descriptive summary tách theo cohort/condition/stage, không gộp preliminary
với main. ANOVA đòi main cohort, đủ năm stages và nhóm cân bằng; không impute missing ratings.
Không lưu tên, điện thoại, tài khoản hoặc audio trong contracts này.

## Statistical analysis

Tác giả dùng JAMOVI, alpha .05, independent t-test, one-way ANOVA, repeated/mixed ANOVA,
Greenhouse–Geisser correction khi cần, Tukey posthoc và thảo luận bootstrap robustness.
Thiếu participant raw data, covariance và cấu hình phân tích nên chưa tái lập được các kiểm định.

Local có mean/sample SD, optional SciPy t-test/one-way ANOVA, pooled Cohen d, eta² và standard
balanced **uncorrected** repeated/mixed ANOVA cho stage và stage×group. Chưa có GG, bootstrap,
Tukey hoặc between-group main-effect test trong helper này. Phương pháp và công thức nằm ở
[ALGORITHMS](ALGORITHMS.md); không gọi helper là exact reconstruction của JAMOVI analysis.

Table 21 báo single warning 5.13±1.56, control 4.73±1.66, p=.339, d=.25. Table 22 báo interaction
p=.031; Table 23 báo omnibus group differences stage 4 p=.039 và stage 5 p=.024. Chúng chỉ là
REPORTED_BY_AUTHORS, không local test outputs. Omnibus significance không chứng minh mọi pairwise
superiority và không là bằng chứng giảm thiệt hại thanh toán. Xem [reported archives](REPORTED_RESULTS.md).

## Validity và ethics

Main N=90 thấp hơn power recommendation; scenario hẹp, predictions chọn trước, study awareness,
thang tự báo cáo, hypothetical stakes và cue confounds hạn chế khả năng khái quát hóa. Không có
Vietnamese payment-transfer condition hoặc field experiment. Author IRB/consent không cấp phép
cho nghiên cứu mới của ScamMind. Nhiệm vụ này không tuyển người, ghi âm hoặc chạy thí nghiệm.

Future study cần approval mới, consent/debrief, harm review, randomization, quyền dùng stimuli,
data access và kế hoạch kiểm wrong-model condition. Đây là việc được đề xuất, chưa tự bắt đầu.
