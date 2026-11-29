# Module: scammind-contracts

Distribution nằm trong `packages/contracts`; public import từ `scammind_contracts`. Sáu exports:
ConversationMessage, Conversation, EvidenceReference, ModelConfiguration, ModelRequest,
ModelResponse. Không export Contract/Identifier/Text như API ổn định; đây là implementation nội bộ.

Trách nhiệm là validation và serialization của dữ liệu nền tảng, không có persistence, risk
classification hoặc vendor I/O. Chỉ phụ thuộc Pydantic và standard library. Constraints đầy đủ
tại [DATA_CONTRACTS](../architecture/DATA_CONTRACTS.md), implementation là nguồn chuẩn.

```python
from scammind_contracts import Conversation, ConversationMessage, EvidenceReference

message = ConversationMessage(message_id="m1", role="user", content="Xin chào")
conversation = Conversation(conversation_id="c1", messages=(message,))
reference = EvidenceReference(conversation_id="c1", message_id="m1", start_char=0, end_char=3)
assert reference.resolve(conversation) == "Xin"
```

Đây là synthetic example. `model_dump_json`/`model_validate_json` hỗ trợ round-trip;
`scripts/export_schemas.py` sinh sáu schema files. Cross-field validation không được thể hiện
đầy đủ trong JSON Schema; consumer cần giữ contract semantics.

Verification nằm ở `tests/test_contracts.py`; không có API endpoint. Mở rộng theo use case
đã rõ, cập nhật callers, tests và docs; chưa thiết kế cognitive/risk schema.
