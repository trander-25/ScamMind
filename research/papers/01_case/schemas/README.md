# schemas

- **Mục đích:** Machine-readable snapshots của models.
- **Phạm vi:** Sáu schemas: CASE subset, safety, record, runtime config, label, report.
- **Được đặt:** Generated JSON schemas với incompleteness/provenance rõ cho CASE subset.
- **Không đặt:** Full Google schema tự bịa hoặc product risk fields.
- **Phụ thuộc:** Nguồn chuẩn Pydantic schemas.py/configuration.py/evaluation.py; cross-field implication có if/then.
- **Mở rộng:** Chạy python -m case_reproduction.export_schemas qua uv package rồi review DATA_SCHEMA và test snapshot.

