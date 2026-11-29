# pipelines

- **Mục đích:** Phân tách baseline, experiment và product orchestration.
- **Phạm vi:** Chưa có pipeline code hoặc executable configuration.
- **Được đặt:** Phối hợp các public components theo config và task cụ thể.
- **Không đặt:** Provider internals, UI logic hoặc method bị copy từ paper.
- **Phụ thuộc:** Experimental được dùng papers; product chỉ capabilities/baselines/infrastructure.
- **Mở rộng:** Chốt input/output và execution semantics trước khi tạo runner/factory.

