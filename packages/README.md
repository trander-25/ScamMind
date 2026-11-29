# packages

- **Mục đích:** Chứa thư viện tái sử dụng có ranh giới rõ.
- **Phạm vi:** Hai workspace members đang chạy: contracts và llm_providers; shared/capabilities chưa có package.
- **Được đặt:** Contracts, neutral I/O adapters, utilities có nhu cầu thật và capabilities đã promotion.
- **Không đặt:** Paper implementation hoặc orchestration thuộc product/experimental.
- **Phụ thuộc:** Không package nào import research, pipelines hoặc apps; capabilities không kéo research ngược vào.
- **Mở rộng:** Thêm member bằng đường dẫn explicit khi đã có code; cập nhật pyproject, lock, docs và boundary tests.

