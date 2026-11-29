# AI agent onboarding

1. Đọc root AGENTS/docs INDEX và package README/AGENTS.
2. Đọc PAPER_SUMMARY, ARCHITECTURE, DATA_SCHEMA để hiểu phương pháp và contracts.
3. Đọc SOURCE_CODE_MAP, PAPER_CODE_MAPPING, DISCREPANCIES trước thay hành vi.
4. Đọc IMPLEMENTATION_STATUS, TRACEABILITY_MATRIX, LIMITATIONS để biết đâu là code và đâu còn thiếu.
5. Dùng REPRODUCIBILITY chạy demo/checks theo phạm vi; không mở live phase tự động.

Entry point là CLI; modules inject shared LLMProvider và ModelConfiguration, không import CASE.
Native models preserve raw labels/extra fields; normalization là adapter tách biệt. Prediction
khác GroundTruth; defensive_export không xuất continuation hoặc quyền thanh toán. Prompt files
được truyền bằng path, không hard-code prompt/model thật vào business logic.

Extension points: thay provider ở constructor, thay parser profile bằng adapter có version,
read-only native loader mới, semantic judge implementation giữ score lineage, statistical estimator
khác có method tag, storage/report ngoài algorithms. Muốn shared capability cần evaluation/ADR;
không move source để reuse tùy tiện. GPU training chưa có backend, chỉ config/dry-run.

Assets gốc nằm ignored;source commit/hash/rights ở manifests. No LICENSE upstream nghĩa không
vendor code. FullCSID sign-in, actual settings/SBS/human raw data/weights missing. Không dựng synthetic
dataset thay thế hoặc guess hyperparameters thành original. Không sửa reported numbers để khớp
narrative; nếu phát hiện transcription issue, kiểm PDF final và ghi changelog/source locator.

Mock scores/accuracy chỉ kiểm cấu trúc. Future nghiên cứu bắt đầu bằng resource/rights review,
resolve discrepancies, pin run manifest và authorization riêng. Mọi thay đổi cập nhật docs/schema/
traceability/status/changelog cùng lượt; chạy test trực tiếp, không full benchmark hoặc API.
