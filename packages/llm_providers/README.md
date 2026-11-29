# llm_providers

- **Mục đích:** Định nghĩa async provider boundary và offline fake.
- **Phạm vi:** Protocol generate/generate_structured; fake FIFO, không gọi mạng.
- **Được đặt:** Neutral interface, FakeLLMProvider; real adapters chỉ khi có nhiệm vụ.
- **Không đặt:** Paper logic, product decisions hoặc hard-coded model selection.
- **Phụ thuộc:** Chỉ contracts, Pydantic, standard library hiện tại; không research/product.
- **Mở rộng:** Thêm adapter sau khi rõ provider capabilities, config và failure semantics; cập nhật module docs/tests.

