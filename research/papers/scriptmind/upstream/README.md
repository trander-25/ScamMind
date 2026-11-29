# Upstream snapshot boundary

Metadata tại repository_manifest.yaml; original checkout ở workspace `artifacts/upstream/scriptmind`,
đã Git-ignore. main SHA 9c8e860e7f447a1b521700c03204153222ba689b, commit date
2025-11-12T12:56:38+09:00, acquired 2026-11-28. Sáu Python files/README đã đọc và phân tích,
không chạy/import upstream. Không LICENSE/settings.yaml/dependency lock/dataset trong snapshot.

Không chỉnh code gốc hoặc copy vào Git. Reacquire bằng shallow clone official URL vào một
ignored directory mới, rồi kiểm git rev-parse HEAD và checksum từng file theo manifest; nếu main
đã thay, fetch **commit đã pin**, không âm thầm dùng latest. Existing snapshot phải kiểm remote
và status trước update. Dataset repeat downloader riêng ở CLI download-assets; không bypass Drive login.

Không phải submodule hoặc runtime dependency. Local code độc lập ở src/scriptmind_reproduction.
Xem docs/SOURCE_CODE_MAP.md và docs/DISCREPANCIES.md trước dùng source như evidence.
