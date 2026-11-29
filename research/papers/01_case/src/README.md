# src

- **Mục đích:** Implementation offline trong import root case_reproduction.
- **Phạm vi:** Components thật cho interview/extraction/storage/batch/evaluation; không placeholder.
- **Được đặt:** Code của CASE và project adapters có provenance.
- **Không đặt:** Code paper khác, vendor SDK riêng hoặc product risk logic.
- **Phụ thuộc:** Shared scammind_contracts, scammind_llm_providers, Pydantic/PyYAML/stdlib.
- **Mở rộng:** Giữ seam tại interfaces.py; không promote shared capability khi chưa có evidence/ADR.

