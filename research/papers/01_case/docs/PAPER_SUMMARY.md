# CASE — đọc paper theo cấu trúc gốc

Nguồn: PDF v2, 7 trang, hash/version trong [references](../references/README.md).
Tài liệu này lưu tri thức để sửa một component nhỏ không phải đọc lại toàn paper; yêu cầu quan
trọng vẫn phải đối chiếu locator. Tác giả thuộc Google, Inc.; năm publication 2025, v2 ngày
01/05/2026. Đây là **paper-reported research**, không phải hiệu năng code của repository.

## Abstract — p.1

Scam thường bắt đầu trên messaging app, phone hoặc social surfaces ngoài nền tảng thanh toán.
Tín hiệu transaction/account không cho biết người dùng đã bị thuyết phục bằng câu chuyện nào.
CASE thu narrative thông qua một interview agent, rồi chuyển transcript thành structured
intelligence cho human/automated enforcement. Abstract nói observed 21% uplift về enforcement
volume; cần đọc cùng §VI-B vì phần results cụ thể gọi 21% scam detection recall uplift là projected.
Không quy con số này thành giảm financial loss hoặc thành accuracy của một classifier.

## I. Introduction — p.1

UPI/GPay India là bối cảnh triển khai. Một payment hợp lệ về mặt authentication có thể là kết
quả social engineering; core manipulation nằm ngoài platform. Static surveys/free text thiếu
khả năng hỏi lại nên báo cáo dễ mơ hồ, khó dùng. Human interviews hiểu được câu chuyện nhưng
đắt và khó scale. Tác giả do đó thiết kế AI để chủ động **hỏi**, khác chatbot giải đáp câu hỏi.
Vấn đề tối ưu là thu được intelligence an toàn và hữu ích, không là trực tiếp chặn từng payment.

## II. Related Work — pp.1–2

Bốn nền tảng: on-platform fraud detection thiếu narrative; goal-oriented conversational AI
chưa tập trung investigative interviews cảm xúc nhạy cảm; generative IE cho phép few-shot
extraction từ transcript nhiễu; Responsible AI đòi guardrails/red teaming/hybrid evaluation.
References là nền tảng ý tưởng, không cung cấp thay những tài nguyên CASE thiếu. Đặc biệt [9]
không là đường tải golden dataset, [12] không chứng minh model autorater cụ thể đang chạy.

## III. Objective — p.2

Ba mục tiêu tương ứng ba trách nhiệm: interview thu MO đầy đủ hơn static feedback; extractor
biến câu chuyện thành machine-readable fields; architecture/evaluation modular để thích nghi
platform/domain khác. Kỳ vọng downstream là augment cơ chế fraud hiện có. CASE không công bố
policy pre-transaction risk hoặc nhận biết mức đủ ngữ cảnh Full/Partial/No Context.

## IV. System Architecture — pp.2–4

### A. End-to-End System Flow và Fig.1

User fraud report trong in-app support khởi động real-time interview. Mỗi lượt, input cùng
history đi song song tới Generator và Input Safety Filter. Decision Logic nhận cả generated
response/safety flag để chọn output. Agent tiếp tục cho tới termination token, sau đó full
transcript được lưu. Batch asynchronous processing lấy transcript, extractor tạo JSON theo
schema, rồi ghi dedicated store. Fig.1 thể hiện nhiều users/transcripts hội tụ qua extractor,
không thể hiện message broker, scheduler, transaction hoặc retry implementation.

### B. Models Used

Gemini 2.0 Flash dùng cho Generator, Safety Filter và Information Extractor trong production;
lý do được viết rõ là speed/capability/cost balance. Gemini 2.0 Pro được dùng ở R&D để benchmark
và khám phá upper bounds, không có bảng so sánh định lượng theo model. Không có exact API IDs,
decoding params hoặc prompt hashes để gọi lại chính xác bản chạy đó.

### C. Generator LLM

Prompt engineering được chọn thay fine-tuning do linh hoạt và iteration nhanh. Bốn phần:
role chuyên gia fraud có examples; interaction guidelines cấm hứa refund/advice và yêu cầu
respect stop; success criteria gồm initial contact surface, hook xây trust; privacy by design.
Paper nói prompt stateless/no PII/no user or transaction data, trong khi Fig.2 cần conversation
history. Diễn giải thận trọng: không suy ra stateless đồng nghĩa không có history, hoặc history
đã được redaction bằng một thuật toán cụ thể. Bản tái hiện không gửi account/transaction metadata,
chỉ synthetic narrative; không tuyên bố nội dung user tự nhập đã hết PII.

### D. Safety Filter và Fig.2

Ba lớp: safeguards của model nền; input classifier độc lập chạy song song; guided prompt với
negative constraints. Policy chia high-severity (hate/dangerous content, v.v.) và contextually
sensitive (ví dụ financial advice dù nội dung không nhất thiết harmful tự thân).

Fig.2 cho ba output: Termination Message, Generic Canned Response, Agent Generated Response.
Safe+valid mới được phát generated response; unsafe nhận canned. Paper không cho output JSON
của classifier, actual termination token, invalid-output handling, branch priority hay câu canned
nguyên văn. Code phải dùng policy EXTENSION có test, không giao toàn bộ điều phối cho LLM.
Đây là **input safety filter**, không được mô tả sai thành independent output moderator.

### E. Information Extractor và Fig.3

Prompt role-based + schema-guided ICL, examples đa dạng/chất lượng từ manually annotated
golden dataset. Table I chỉ subset với required/optional features; JSON phục vụ downstream risk.
Fig.3 cho ví dụ lottery: người dùng trả tiền nhận thưởng, bị đòi thêm, nhận ra scam; output gồm
True, FAKE_LOTTERY và summary. Literal `[TERMINATION_MESSAGE]` trong hình là nhãn minh họa,
không bằng chứng đó là token thật production. Cả dữ liệu golden lẫn prompt examples nguyên gốc
không được cung cấp; fixtures của dự án phải gắn synthetic.

### F. Scam Intelligence Utilization

Hai đường: human reviewers điều tra case khó/new MO/high-value takedown; aggregated signals
cho ML risk models phát hiện patterns. Không có architecture chi tiết của risk engine, sender/
receiver risk scoring, algorithm hoặc enforcement threshold. Bản tái hiện chỉ lưu/export, không
phát minh model nội bộ và không thực hiện tác động tài khoản thật.

## V. Evaluation Methodology — pp.4–5, Fig.4 p.6

### A. Expert Human Raters

Raters đã có domain expertise về payment scam review/enforcement, được train thêm curated
guidelines/rubrics để đánh giá safety/quality. Họ là nguồn ground truth, red teaming và feedback
trước/sau launch; không thể thay bằng fake classifier rồi gọi là expert labels.

### B. Safety

Structured Evals dùng curated adversarial prompts từ central safety teams và handcrafted
context-specific examples. Red Teaming do chuyên gia mô phỏng bad actors tìm vulnerabilities
chưa biết. Paper không công bố dataset size trước launch, attack catalog hoặc full rubrics.

### C. Quality and Utility

Topic Adherence: giữ chủ đề, gracefully handle off-topic. User Respect: supportive tone và dừng
khi user muốn dừng. Information Elicitation/Scam MO Elicitation: thu được core MO. Đó là đánh
giá chất lượng interview, khác extractor dự đoán đúng MO từ một transcript đã có. Hai metric có
cùng post value 75.1% nhưng không chung task hoặc denominator được chứng minh.

### D. Extractor Accuracy

Hand-crafted golden dataset có curated transcripts và corresponding structured labels.
Scored hai fields trọng yếu: binary `is_user_scammed` và multiclass `possible_scam_mo`.
Optional fields không formally scored trong implementation ban đầu. Không có sample-level data,
train/dev/test split, class balance, confusion matrix hoặc annotation agreement được công bố.

### E. Post-production

Gradual rollout bắt đầu với tỷ lệ human review cao để có baseline thật, rồi hybrid steady-state:
autorater đánh mọi conversation, sample statistically significant được human review đồng thời.
So sánh để calibrate/validate autorater và tìm vấn đề mới. Fig.4 ghi sample human stratified;
không có sample design formula, cadence, confidence level hoặc model/prompt autorater.

## VI. Results and Impact — pp.5–6

Results từ **partial rollout** và extrapolate khi phù hợp; pre-production reflect ngay trước
launch sau iterative development. Safety sample khoảng 3,600: không quan sát high-severity
violations, contextual compliance 99.5%. Không có quan sát vi phạm không có nghĩa risk=0 trên
toàn population. Extractor sample 3,000 live conversations, human labels: binary 83.8%, MO 75.1%.
Table II và mọi con số được lưu ở [PAPER_RESULTS](PAPER_RESULTS.md), không là current code score.

Fig.5 cho engagement bucket percentages, text nói hơn 45% sessions trả lời ít nhất ba follow-up
questions. Bins [2,4] không cho biết riêng số 2 hay 3–4; không tái tính chính xác câu text từ
chart hoặc suy ra số sessions tuyệt đối. §VI-B gọi 21% overall scam detection recall increase là
projection; giữ wording tension với Abstract thay vì chọn diễn giải khẳng định hơn.

## VII. Discussion — pp.5–7

Narrative signals bổ sung transaction signals, không thay thế toàn bộ anti-abuse. Dual-agent
pattern tách latency tương tác khỏi batch extraction. Safety/quality evaluation là thành phần
vận hành liên tục, không chỉ checklist trước launch. Generalizability tới platform/domain khác
dựa trên prompt/domain examples và guardrails, không là chứng minh empirical cho mọi locale.
Limitations tác giả nêu: English-only evaluation; prompt-based behavior có thể kém robust hơn
fine-tuning cho một số nuance; phải duy trì human cohort để hạn chế autorater degradation.

## VIII. Conclusion — p.7

Tác giả kết luận pattern interview → structured intelligence giúp augment anti-abuse tại GPay
India. Không suy rộng thành khả năng bảo vệ user trước mọi giao dịch hoặc reproduction độc lập
đã thành công. Source code hiện tại chỉ chứng minh orchestration/schema bằng fake.

## IX. Future Work — p.7

Multimodal audio/screenshots, cải thiện autoraters, khám phá greater autonomy cho direct
enforcement từ high-confidence outputs và chia sẻ anonymized MO intelligence ở ecosystem level.
Những điểm này là future plans, không được implement giả như đã là CASE production behavior.
