# contracts

- **Mục đích:** Định nghĩa sáu foundational Pydantic data contracts.
- **Phạm vi:** Validation, serialization và JSON Schema; không có domain risk schema.
- **Được đặt:** ConversationMessage, Conversation, EvidenceReference, ModelConfiguration, ModelRequest, ModelResponse.
- **Không đặt:** Vendor adapters, cognitive taxonomy, pipeline logic hoặc storage.
- **Phụ thuộc:** Chỉ Pydantic và standard library; đứng ở đáy dependency graph.
- **Mở rộng:** Thay đổi public fields phải đồng bộ caller/test/DATA_CONTRACTS. Xem docs/modules/CONTRACTS.md từ root.

