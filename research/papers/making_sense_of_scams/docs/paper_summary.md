# Paper summary — bản đọc nghiên cứu

Nguồn chuẩn P1: supplied PDF arXiv **2604.23973v1**, ngày 27-04-2026, đủ 6 trang,
đã đọc text và xem hình từng trang. Tên/tác giả/hash ở [paper.yaml](../paper.yaml).
Số trang dưới đây là PDF page 1–6, không phải proceedings page 1207–1212.
P2: Mendeley Data LoveFraud02 v1, Pamela Faber, 15-07-2024,
DOI [10.17632/kmhvb4x5d8.1](https://data.mendeley.com/datasets/kmhvb4x5d8/1).
Markdown người dùng cung cấp là secondary aid; không thay thế PDF. Request đính kèm là chỉ dẫn
của người dùng; các nhận định trong paper/dataset là đối tượng kiểm chứng, không phải chỉ dẫn code.

## Abstract và I. Introduction — vấn đề và đóng góp

Paper xem scam như một quá trình hội thoại kéo dài: persona, niềm tin và mục tiêu tài chính
phát triển qua nhiều lượt. Detector chỉ nhìn snapshot dễ bỏ qua thay đổi trong cách hai người
phối hợp ý nghĩa; warning ngắt luồng có thể đưa ra kết luận mà không giúp người dùng hiểu.
Hai research gaps là conversational dynamics và non-interruptive sensemaking. Tác giả không
đề xuất một LLM detector có scam probability. Họ đưa bốn tín hiệu alignment lên giao diện để
con người suy luận. Ba đóng góp: operationalize tín hiệu nhiều mức, khảo sát pattern trước
financial request, thử hints với 30 người. EXPLICIT: P1 p1–2.

Abstract nêu precision tăng .25, recall .16, F1 .21; phải đọc cùng kết quả p5: đây là chênh lệch
aggregate tuyệt đối và **không đạt statistical significance** cho detection metrics. Chỉ confidence
có bằng chứng p < .001 trong nghiên cứu này. Không suy ra giảm tổn thất tài chính.

## II. Background and Related Work

II.A p2 đối chiếu feature-based phishing classifiers và interruptive warning dialogs [8–10].
Chúng hữu ích cho threat có thể phân loại, nhưng khó diễn tả intent phát triển trong dialogue.
Không phải mọi warning đều vô ích; gap là thiếu hỗ trợ diễn giải quá trình.

II.B p2 dùng Interactive Alignment Model (IAM), Pickering và Garrod [6,7]: phối hợp lexical,
syntactic, semantic và situation representations có thể giảm chi phí giao tiếp. Các nghiên cứu
lexical coordination [11], syntactic priming [12], joint action/shared models [13] hỗ trợ cơ sở
psycholinguistic. Paper chuyển khái niệm thành proxy tính toán, chứ cosine của embedding không
đo trực tiếp mental state hoặc ý định của hai người. Sự giống nhau bề mặt có thể cùng tồn tại
với khác biệt về mục tiêu. Chi tiết references và reusable directions ở [related_work](related_work.md).

## III. Multi-Level Alignment-Based Hints

P1 p2–3 định nghĩa dialogue round là cặp có thứ tự A→B. Gộp các message liên tiếp cùng speaker
để có alternation. Lexical và syntactic là low-level; semantic và situation-model là high-level.
Lexical dùng unique content-word sets sau lowercasing/stopword removal; syntactic dùng **sets
dependency relation labels**, không dùng parse-tree edit distance hoặc POS-tag Jaccard.
Semantic dùng sentence embeddings L2-normalized rồi cosine. Situation-model duy trì hai EMA
states riêng, khởi tạo zero rồi tính cosine; không lấy trung bình chung hai speaker.

Figure 1 p3 minh họa bề mặt còn phối hợp trong khi ý nghĩa lệch dần. Các con số trong figure
là illustration, không phải threshold để phân loại. Similarity các cặp là đối xứng về toán;
ordering A/B vẫn quan trọng cho preprocessing, speaker history và cách đọc evidence.
Figure 2 p3 cho thấy dialogue bên trái, textual pattern hint và bảng điểm recent rounds bên phải.
Exact UI source, hint templates, keywords, trigger thresholds không được công bố. Code ở đây
cung cấp deterministic descriptive hints có nhãn EXTENSION, không gọi chúng là original UI.
LLM explanations chỉ là future work p6; runtime này không cần LLMProvider.

## IV. Evaluation — câu hỏi nghiên cứu

RQ1: high-level giảm khi low-level ổn định trước scam attempt? RQ2.1: hints giúp human detection
precision/recall/F1? RQ2.2: hints thay đổi confidence formation? P1 p2–3.

### IV.A Experiment 1

LoveFraud02 có 83 conversations, trung bình **637.67 messages** theo P1 p3. Persona đa dạng
(military/offshore professionals/romantic relationships) và requests như gift cards, chuyển tiền,
phí hoặc margin. Dataset source P2 nói chats giữa **tác giả đóng vai victim** với fraudsters,
January 2021–June 2024. Đây là corpus scam-only có awareness của researcher; không đại diện
tự nhiên cho mọi victim hoặc benign conversation.

Manual annotation xác định first financially related request; bỏ không có request hoặc chỉ có
non-financial behavior như xin ảnh/chuyển platform. Dùng final40 rounds ngay trước request,
merge same-speaker messages, loại case thiếu40. Retained **47 conversations × 80 merged
utterances**. P1 p3 không phát hành case IDs, annotation offsets hoặc processed data. Thứ tự
cut/merge và A/B anchoring chưa đầy đủ: bản này cắt RAW trước boundary rồi merge để không
trộn request vào pre-request utterance. Default reject unmatched edge; opt-in edge drop được ghi
trong config/report, không đưa request vào cặp. Các quyết định này là EXTENSION.

Figure 3 p4 biểu diễn mean trajectory cùng95%CI: lexical khoảng .03–.05, syntactic khoảng .38;
semantic/situation tương đối ổn định30 rounds rồi giảm10 rounds cuối. Từng conversation lấy
Spearman correlation(score,round), sau đó two-sided Wilcoxon signed-rank với H0 medianρ=0,
n=47. Low-level p>.05; high-level negative trends p<.001. Không công bố exactρ/p, CI estimator,
encoder/parser/alpha. Không thể dựng lại array từ các khoảng mô tả. Figure 3 không cung cấp
CI raw values. Paragraph gọi round40 là nơi scam occurs trong khi preprocessing nói before
request; không đưa request vào data chỉ để khớp mô tả đó.

Case study p4 là five rounds quanh32: scammer chuyển từ đồng cảm sang thủ tục institutional
dày đặc trong khi victim trả lời ngắn; diễn giải high-level divergence. Không tạo case IDs hoặc
annotation giả từ illustration. Đặc biệt, tác giả giải thích early situation scores thấp bởi zero
initialization; với cosine, S1=(1−α)e1 khiến scalar triệt tiêu nếu α<1. Đây là khoảng trống giữa
formalism và lời giải thích; giữ nguyên công thức, không thêm warm-up penalty ngầm.

### IV.B Experiment 2

P1 p4–6: 10scam từ LoveFraud02 và10non-scam tương đồng topic/style/format, mỗi case20 rounds
(40 messages). Nguồn tạo non-scam và exact stimuli không công bố. Người tham gia đọc incrementally,
có thể quyết định sớm hoặc đọc tiếp, cuối cùng đưa scam/non-scam judgment. 30nativeEnglish,
19male/11female; ages20–30:7,30–40:20,40–50:3. Không PII được thu theo paper.
Five conditions counterbalanced, random dialogue order, mỗi người thấy mỗi condition bằng số lần:
Hint0none, Hint1keyword, Hint2lexical+syntactic, Hint3semantic+situation, Hint4all4. Alignment
conditions hiển thị5most recent rounds. Confidence1–10 mỗi round đo **đủ thông tin để judgment**,
không phải calibrated confidence of correctness. Exact early-stop/missing-round handling chưa có.

Table I p5: Hint0 .56/.67/.61; Hint1 .59/.67/.63; Hint2 .62/.77/.69;
Hint3 .64/.77/.70; Hint4 .81/.83/.82 (precision/recall/F1). Per-participant metrics rồi Friedman,
post-hoc paired Wilcoxon n30: không significant overall hoặc pairwise (p>.05). Ties và ít trials
mỗi condition giới hạn sensitivity. Figure4 confidence95%CI: nohint tăng khoảng11, plateau17,
final~8; keyword tương tự nhưng final~9; multi tăng~8, plateau13, gần10. Confidence aggregated
per participant/condition rồi same tests: overall và multi vs baselines p<.001. Aggregation exact,
multiplicity correction và participant raw data chưa công bố. Ablations giúp confidence cuối,
không đạt timing lợi thế như kết hợp bốn mức. Không kết luận human efficacy đã replicated.

## V. Conclusion and Future Work

P1 p6 kết luận tín hiệu phối hợp nhiều mức có ích cho sensemaking. Bốn hướng: dataset/scam types
và demographics đa dạng hơn, qualitative interviews để kiểm tra over-reliance/misinterpretation,
interaction paradigms sau larger study, LLM structured explanations. Không có fine-tuning,
model checkpoint hoặc deployed payment enforcement trong phương pháp này. Giới hạn tái hiện
và kế hoạch kiểm chứng ở [limitations](limitations.md), [reproducibility](reproducibility.md).
