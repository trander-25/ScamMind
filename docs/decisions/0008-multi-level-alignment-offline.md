# ADR-0008 — Independent Multi-Level Alignment offline research

Status: Accepted. Ngày2026-11-28. Phạm vi: yêu cầu người dùng tích hợp paper arXiv2604.23973v1.

Context: repository có shared contracts/providers và các paper độc lập. Alignmentpaper có bốn
công thức, manualboundary methodology, humanhintstudy; không phải agenticLLMpipeline. Official
sourcearchive không có implementation/settings/annotations/humanrecords. LoveFraud02v1CC BY4
83TXT có thể thu hợp lệ; hội thoại có privacy và ecologicalvalidity caveats.

Decision: thêm member `scammind-research-alignment` tại research/papers/making_sense_of_scams,
shared Conversation adapter và paper-local tokenizer/parser/embedding protocols. Implement math
và offline experiment infrastructure; config alpha/backends/hints/numerics/statistics rõ EXTENSION.
Default không model/network; SciPy/Matplotlib optional. Localmodel adapters chỉ nhận existingdirs,
runtime chưa pretrainedverified. Raw/source assets ignored; hashes/metadata và reportedresults tracked.

Alternatives: shared capabilities ngay sẽ promotion trước evaluation; dùng LLM tạo similarity/hints
sẽ đổi phương pháp; tự chọn missingauthorparams mà gọi exactreproduction sẽ sai fidelity.
Chọn độc lập, typed evidence và missingness để nghiên cứu sau này không mất provenance.

Consequences: offlinealgorithms có thể reuse qua DI; exactscore/cohort/userstudy reproduction còn
blocked. Không sửa CASE/APP/SCRIPTMIND/PreScam source hoặc productpipelines. Human detection
improvements chưa statistically significant trong paper; confidence không calibratedcorrectness.
Promotion cần evaluation và ADR mới, không được suy ra từ việc unit tests pass.

Evidence: [paper package](../../research/papers/making_sense_of_scams/README.md),
[audit](../../research/papers/making_sense_of_scams/docs/reproducibility.md),
[resources](../../research/papers/making_sense_of_scams/resources/manifest.json).
