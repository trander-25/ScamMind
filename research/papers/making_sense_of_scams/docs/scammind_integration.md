# Future integration và Vietnamese support — EXTENSION proposed

Chưa promotion vào capabilities/product; package độc lập và không import paper khác. Contract
AnalysisResult cung cấp observed signals/evidence IDs/config IDs/limitations, không verdict hoặc
fraud probability. Shared Conversation adapter cần role mapping do caller sở hữu; role người dùng
report CASE không đồng nghĩa hai speaker scam dialogue. Không chạy alignment trên câu hỏi CASE
và câu trả lời victim rồi diễn giải như scammer/victim coordination.

| Context | Hành vi hiện tại / khả năng tích hợp sau này |
| --- | --- |
| FULL | Caller xác nhận fullcontext; phân tích toàn prefix có thật, speaker states và trajectory evidence |
| PARTIAL | Chỉ quan sát suppliedprefix/window; resetzero tại windowstart và báo historymissing; không chèn phần tương lai |
| NONE | Empty conversation trả trajectories rỗng, missingcontext và nohint; không số alignment giả |

Gợi ý interface tương lai: CASE/context acquisition cung cấp original bilateral transcript có consent;
SCRIPTMIND có thể nhận observedpatterns để đối chiếu crime-script evidence; PreScam có thể so
progression forecast với prefix dynamics, không lấy future continuation làm observedalignment.
Transaction/psychologicalrisk/reasoning nhận independent evidence channel; adapter phải giữ round IDs,
source messages và unknowns. LLM explanation tương lai chỉ dùng scores/evidence có thật, không
được biến similarity divergence thành kết luận intent. Payment intervention cần evaluation/ADR riêng.

## Vietnamese resources đã kiểm tra, chưa chạy

| Resource | Primary source / license | Integration requirement / giới hạn |
| --- | --- | --- |
| VnCoreNLP | [repo](https://github.com/vncorenlp/VnCoreNLP), LICENSE.md GPLv3-or-later | Java/tokenization+dependency; word segmentation và tagset cần pin; đánh giá license trước distribution |
| PhoNLP | [repo](https://github.com/VinAIResearch/PhoNLP), current LICENSE BSD3-Clause | Word-segmented input, PyTorch/PhoBERT; model weights rights riêng. Paper2021 nói Apache2 nhưng current repo BSD3: không xóa discrepancy |
| Vietnamese stopwords | [repo](https://github.com/stopwords/vietnamese-stopwords) | Multiword entries cần align tokenizer; license chưa xác minh tường minh, index-only không copy list |
| paraphrase-multilingual-MiniLM-L12-v2 | [modelcard](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), Apache2 | 384-dimensional multilingual encoder candidate; local files/revision/pooling/truncation must pin, không paper-original encoder |

Regex whitespace/tokenization trong demo không đủ word segmentation tiếng Việt. Dấu/Unicode,
code-switching, money expressions, repeated function words và parser label spaces làm score khác.
Cần paired bilingual benign/scam dialogues, human boundary annotations, language-specific validation,
threshold recalibration và robustness study; paper không đánh giá Vietnamese. Không tải checkpoint
trong task này. Existing VietnameseSMS là relatedshorttext, không substitute bilateral conversation
hoặc LoveFraud02 human study. Full/Partial cũng cần đánh giá missing history sensitivity.
