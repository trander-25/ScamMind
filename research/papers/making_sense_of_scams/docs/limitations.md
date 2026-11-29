# Limitations, unavailable resources và unresolved questions

Author-acknowledged P1 §V p6: LoveFraud02-only/30 participants, demographic skew; cần scam types,
larger diverse study, qualitative interviews, kiểm tra over-reliance/misinterpretation và alternative
interaction designs. Statistical nonsignificance detection p5 cần giữ trong mọi downstream report.

UNDISCLOSED sau full6pages/source discovery: encoder/model revision/pooling/truncation;
dependency parser/model/tagset; exact tokenization/content words/stoplist; actualalpha; pattern
thresholds/keywords/templates; annotation47 caseIDs/request offsets; exact20 stimuli và benign source;
original code/UI; confidence raw data/early-stop policy; exact CI estimator/ρ/p/multiplecomparison
procedure. Search không thấy không chứng minh tác giả chưa từng công bố; bounded query log lưu
resources/manifest.json và references/resources.yaml, cần revisit trước liveevaluation.

Internal consistency: formal zero-initialized EMA+cosine không tự giảm first-round score do magnitude;
paper p4 giải thích early situation thấp chưa đủ. Preprocessing says before request nhưng Fig3
description gọi40nơi scamoccurs. Không sửaformalism hoặc leak financial request để épfigure.

Implementation deviations EXTENSION: cut-before-merge/default reject và opt-in recorded orphan trimming;
regex tokenizer+explicit stoplist và local model/suppliedfeature backends; null undefined similarities;
trailing OLS threshold patterns; descriptive hints; Student-t CIs/finite-count reporting/Holm;
explicit seeded assignment helper; FULL/PARTIAL/NONE contract. Local defaults chỉ runnable research
choices, không Google params hoặc original authors settings. Package này không liên quan CASE models.

No experimental reproduction: mathematical functions/unitfixtures đúng không chứng minh trajectories,
patterns hoặc human benefit trên original data. Native reader kiểm tra cấu trúc không manualannotate,
không xử lý full modelcorpus. No benign control Exp1 ⇒ không specificity hoặc falsepositive estimate.
Scam-only corpus và researcher-aware dialogues hạn chế ecologicalvalidity. Financial boundary dùng
future manual label để retrospective alignment40 rounds; online assistant không biết boundarytrước.
Không dùng retrospective window selection làm early detection claim hoặc tune threshold trên test.

Cần hỏi tác giả: actual backends/alpha/stoplist; publiccode/license;47IDs/boundaries/manualprotocol;
non-scam provenance, counterbalance assignment, exacttest settings, confidence missingness;
formalEMA implementation có normalize/warmup nào khác không? Không tự điền câu trả lời.

## Đối chiếu supplemental Markdown người dùng cung cấp

`Papers/making-sense-of-scams.md` đã đọc để đối chiếu, không dùng như source of truth.
Tài liệu đó gọi detection improvements là statistically significant và ghi +25%/+16%/+21%;
P1 §IV.B p5 nói tests không significant cho detection, còn các chênh lệch là percentage points.
Ví dụ keyword trong Markdown không phải original keyword list được paper phát hành. Nhãn
laboratory study cũng không đủ căn cứ từ PDF để chốt setting. Bản tái hiện giữ kết quả và
unknowns theo full PDF/source, không sửa tài liệu nguồn của người dùng.
