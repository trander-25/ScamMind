# Kiểm tra trải nghiệm giám khảo

Ngày 29/11/2026. Phạm vi là frontend dùng API hiện có, bốn entry routes, Phone Simulator, assessment và tài liệu demo. Runtime chạy native trên Uvicorn tại 127.0.0.1:8080.

## Audit và quyết định

Giao diện trước có chat và chọn ví dụ, thiếu luồng thanh toán để thể hiện B2B2C. Refactor tạo PhoneFrame, UI state machine và bảy input fixtures. Trợ lý AI giữ chat cùng secondary assessment. Navigation còn bốn mục, report chuyển vào sidebar.

Bằng chứng ảnh nằm ở `local/judge-review/`. Ảnh có đánh giá trong bài test dùng response fixtures. Runtime gọi API cùng origin và DeepSeekGateway được cấu hình trên server.

## Các kiểm tra đã thực hiện

| Kiểm tra | Kết quả |
| --- | --- |
| node scripts/product_frontend_review.cjs | Pass. Bảy scenario, 1440/820/390/320px, bốn route, thao tác trong phone, consent cho hội thoại, decline, partner pause, error 429, AI unavailable, network interruption và recovery, reload/deep link, chat, history, report, i18n và keyboard. Có assertion optimistic bubble/history khi giữ chậm create response, 202/polling và không còn form tùy chọn. |
| node scripts/product_browser_smoke.cjs | Pass với API và PostgreSQL thật. Tạo session 202, ghi outcome 202, xác nhận final persistence saved qua GET status, đọc lại hai tab 200, xóa 204. 0 inference calls. |
| uv run --locked --extra product pytest tests/test_interactive.py tests/test_product.py tests/test_product_hardening.py -q | 27 passed trong 3,65s ở lần chạy cuối. Bao gồm public Sandbox, ownership, rate limit chung, deferred create/save, ordering, replay, write failure, cache retention và guard session đang xóa. Có StarletteDeprecationWarning cho TestClient/httpx. |
| pytest tests/test_interactive.py -q sau khi bổ sung assertion gửi khi create còn pending | 4 passed trong 2,85s. Chưa gọi provider khi SQL create bị giữ; POST turn vẫn trả 202. |
| Ruff check và format --check apps/api, pipeline config/engine/storage, tests/test_interactive.py | Pass, 9 files format check. |
| mypy apps/api, pipeline config/engine/storage | Pass, 7 source files. |
| node --check các JavaScript thay đổi | Pass. |
| GET /health/live | 200. |
| GET /openapi.json | Bốn POST endpoints có 202 trong response documentation; 201/200 mặc định vẫn được mô tả. |
| Quan sát ảnh trong browser | Đã xem desktop Simulator, Trợ lý AI, landing, cùng mobile 390/320px và Developers ở tablet. Sửa mobile scenario selector để giảm chiều dài trước điện thoại. |

Bộ browser kiểm tra tách fixture API vào Playwright context riêng. Production assets không chứa scripted AI responses. Các file trong local chỉ là đầu ra kiểm tra. Bản native không có frontend bundler, việc kiểm tra asset dùng Node syntax check và tải qua FastAPI.

Public Sandbox theo [ADR-0011](../decisions/0011-public-demo-sandbox.md). Giao diện đã bỏ ô
nhập mã, hướng dẫn phím tắt và đoạn giải thích quyền Intelligence lặp trong assessment.
Thông báo 429 có thời gian chờ khi API gửi Retry-After.

Interactive UX theo [ADR-0012](../decisions/0012-interactive-background-persistence.md).
Đã bỏ disclosure thông tin giao dịch/hội thoại, dùng một ô chat. API fixtures kiểm tra
orchestration và UI; smoke thật chỉ dùng outcome nên không đánh giá chất lượng AI. Desktop
1440px và mobile 390px đã được xem lại bằng ảnh sau thay đổi, không có overflow ở bốn viewport.
Thông báo report dùng “Đã tiếp nhận sự việc” vì final save có thể còn pending.

Smoke bổ sung với API/PostgreSQL đang chạy đã tạo Sandbox công khai 201, chặn đọc thiếu
owner token bằng 404, kết thúc qua decline 200, mở lại trong Simulator và xóa phiên.
0 inference calls và 0 page errors. Kết quả local ở
`local/judge-review/public-sandbox-native.json`.

## Phạm vi còn lại

- OCR ảnh, screenshot upload và nguồn xác minh độc lập chưa có backend. UI nhận nội dung văn bản và ghi rõ cách sử dụng.
- Personal API không cấp Intelligence report, nên một số trường nâng cao chỉ hiển thị khi được server cấp quyền Sandbox.
- Sandbox mở công khai và áp dụng chung giới hạn visitor/IP, ngân sách AI và ownership từng phiên.
- Token usage và một số task events chi tiết chưa được đưa vào session API. Monitor chỉ render fields thực có.
- Outcome giao dịch demo lưu ở browser metadata. Trạng thái hoàn tất AI ở server có thể đến trước quyết định thanh toán demo.
- Hiệu quả mô hình, độ trễ live và chất lượng trả lời của bảy kịch bản chưa được đánh giá lại trong thay đổi này. 0 DeepSeek inference phát sinh từ validation lần này.
- Interactive cache/task dùng RAM trong một native worker. Forced kill có thể mất dữ liệu chưa commit; initial SQL guards vẫn chặn inference khi database chưa sẵn sàng. Multi-worker và durable queue chưa implement.

[Demo guide](../DEMO_GUIDE.md) · [Frontend](../architecture/FRONTEND.md) · [Simulator](../architecture/SANDBOX_ARCHITECTURE.md)

## Bổ sung joint streaming

[ADR-0013](../decisions/0013-joint-streaming-long-context.md) là profile hiện tại. Browser fixture
suite đã exercise SSE text/done và fallback/recovery ở bốn viewport. Kiểm tra native bằng
`node scripts/product_stream_browser_smoke.cjs` đã dùng một message POST/lần với input synthetic,
DeepSeek/PostgreSQL thật; có text khi gửi vẫn bị khóa và không có page errors. Mẫu mới nhất text
đầu 6,682s, toàn lượt 12,249s. Ảnh first/final nằm ở local/streaming-native-*.png và đã được xem.
Bộ Python liên quan gồm test_fast_turn, test_streaming, test_interactive, test_product và
test_product_hardening có 35 tests pass (3,95s ở lần gần nhất). [Chi tiết live/budget và các
fail được sửa](LATENCY_AND_CONTEXT_REVIEW.md). Các bảng ở trên giữ lịch sử đợt UI trước.

## Develop VPS/readability changes

Entry report đã bỏ. Browser fixture suite đã kiểm tra model-suggestion rendering, safe emphasis/
bullets/XSS, font500/600, bốn viewport, SSE và preservation khi HTTP503/service_busy. Các report
trước giữ lịch sử. Actual native browser mới nhất có text đầu5,847s/toàn lượt10,726s; test chat
hai lượt bấm đúng generated question, một session/revision2, vẫn active. 46 targeted Python tests
pass gần nhất. [VPS review](VPS_DEMO_REVIEW.md) ghi protocol, failures/rechecks và phần chưa verify.
