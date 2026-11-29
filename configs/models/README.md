# models

- **Mục đích:** Cấu hình model/provider được validate.
- **Phạm vi:** Có fake.yaml cho smoke offline, không real model.
- **Được đặt:** Provider/model identifiers và generation options đã được contract hỗ trợ.
- **Không đặt:** API keys, model ID hard-code trong business logic hoặc unsupported options.
- **Phụ thuộc:** ModelConfiguration và adapter validation; fake chỉ nhận provider_id=fake.
- **Mở rộng:** Thêm config thật khi có adapter, giữ secret injection riêng.

