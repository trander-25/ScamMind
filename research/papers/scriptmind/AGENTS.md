# Quy tắc SCRIPTMIND research module

Kế thừa [root AGENTS](../../../AGENTS.md). Trước sửa đọc README, docs/ARCHITECTURE.md,
docs/AI_ONBOARDING.md và paper-specific spec/module docs; docs/IMPLEMENTATION_STATUS.md cho tiến độ.

1. Không đổi native methodology/schema/metric ngầm; ghi paper/code/data discrepancies.
2. Phân biệt ORIGINAL_PAPER, ORIGINAL_CODE, REPRODUCTION, ADAPTER, EXTENSION, UNVERIFIED.
   Mapping về EXPLICIT/INFERRED/UNDISCLOSED/EXTENSION ở references/README.md.
3. Schema/interface/algorithm/config thay đổi phải update docs, schemas và traceability cùng diff.
4. Không import implementation CASE/paper khác; reuse shared contracts/LLMProvider, không provider riêng.
5. Không gọi API, tải model weights, train, tuyển participants hoặc ghi âm/monitoring thật tự động.
6. Không sửa results/reported như thể là kết quả mới. Mock luôn MOCK_RESULT; không benchmark claims.
7. Upstream code không LICENSE: giữ ignored snapshot read-only, không copy/redistribute code gốc.
8. Raw data/outputs chỉ ở ignored storage; không log conversation, upload cloud hoặc commit/push assets.
9. Research/non-commercial constraints không tự cho phép dùng tại MoMo TechDay hoặc commercial product.
10. next_utterance chỉ là research field nội bộ; không public scam generation endpoint, new scam scripts,
    specialized checkpoints hoặc tối ưu lời thoại thao túng. Defensive export không có field này.
11. Chỉ chạy focused offline tests. CLI errors không in raw input; không chạy upstream scripts để thử.
12. Update docs/IMPLEMENTATION_STATUS.md, docs/CHANGELOG.md, registry khi progress đổi; giữ source hashes.

Khi đổi nguyên lý SR: Eq.1 cần prediction-error SD; independence Pearson profile không là exact
paper variance. Khi đổi classification eval: FP count/N khác FP/(FP+TN); invalid luôn hiện rõ.
Không cho rằng 13% aggregate claim là +13 accuracy percentage points hoặc omnibus ANOVA chứng
minh mọi pairwise group comparison.
