# examples

- **Mục đích:** Fixtures nhỏ, kiểm soát được, hoàn toàn synthetic.
- **Phạm vi:** demo_fixture.json cho pipeline, evaluation_fixture.jsonl cho label format.
- **Được đặt:** User narratives/scripted replies/outputs gắn synthetic_fixture.
- **Không đặt:** Google golden dataset giả, PII hoặc dùng fixtures làm efficacy benchmark.
- **Phụ thuộc:** OfflineFixture/LabeledExample validation, shared Conversation contract.
- **Mở rộng:** Sửa marker fixture cùng config nếu đổi token; giữ data_origin khi export.

