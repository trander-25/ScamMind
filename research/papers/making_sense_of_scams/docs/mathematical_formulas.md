# Mathematical formulas và numerical contract

Tất cả bốn công thức EXPLICIT từ P1 §III p2; tên biến dưới đây bám paper.

| Mức | Công thức | Input / output |
| --- | --- | --- |
| Lexical | LexAlignₜ=\|Tᴬₜ∩Tᴮₜ\|/\|Tᴬₜ∪Tᴮₜ\| | unique lowercase content words; [0,1] |
| Syntactic | SynAlignₜ=\|Dᴬₜ∩Dᴮₜ\|/\|Dᴬₜ∪Dᴮₜ\| | sets dependency **relation labels**; [0,1] |
| Semantic | SemAlignₜ=cos(eᴬₜ,eᴮₜ) | pretrained sentence embeddings L2-normalized; [−1,1] |
| Situation-Model | Sᵖ₀=0; Sᵖₜ=αSᵖₜ₋₁+(1−α)eᵖₜ; SitAlignₜ=cos(Sᴬₜ,Sᴮₜ) | p∈{A,B}; α∈[0,1] |

Cosine tiêu chuẩn: dot(x,y)/(norm₂(x)norm₂(y)). Không đổi cosine sang [0,1]. Normalize
utterance embeddings **trước** EMA; không renormalize state trước accumulation (sẽ đổi phương pháp).
State riêng từng speaker và conversation. alpha là prior-context weight; alpha lớn giữ history lâu.
Paper không chọn một alpha cụ thể, encoder/revision hoặc dependency parser/tagset.

EXTENSION numerical policy: empty union → null (undefined); union khác rỗng có intersection0 →0.
Zero vector cosine → null; empty embedding/nonfinite/different dimensions → ValueError trước
update, không cập nhật một nửa state. alpha1 giữ state0 nên situation undefined vĩnh viễn;
alpha0 cho situation=semantic hiện tại. S1=(1−α)e1 ⇒ first situation=semantic với α<1 và
nonzero e; lời giải thích early-low ở §IV.A p4 không đủ để suy ra warm-up formula khác.
Không nội suy missing points hoặc ép điểm undefined thành0. Overflow-safe normalization bằng
scale/max-abs và hypot, dot bounded roundoff clamp; state luôn finite. Empty text bị schema reject.

Temporal EXTENSION: trailing window mặc định5 theo UI recent5 (P1 §IV.B p5), mean trên observed
points, OLS slope theo original round indices. Spearman dùng average ranks cho ties; constant
trajectory → null. Cross-level pattern dùng cấu hình **hai low-level slopes stable/nondecreasing
và hai high-level slopes âm**; configurable tolerances là research heuristic, chưa validated.
Không so sánh chênh lệch raw lexical .04 và situation .5 như một fraud score.

Statistics: per-conversationρ dùng Spearman; Wilcoxon 2-sided medianρ=0 tái hiện protocol
P1 §IV.A p4. Sample95%CI bản này chọn Student-t across independent conversations; exact original
CI estimator UNDISCLOSED. Human CI phải aggregate participant trước để tránh pseudoreplication.
Zero/ties policy, multiplicity correction do implementation công bố riêng, không gọi original.
