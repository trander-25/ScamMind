# ADR-0013 — Joint streaming và context dài cho native demo

Ngày 29/11/2026. Status Accepted theo yêu cầu rà soát kiến trúc, dùng API thật và mở rộng demo.
Điều chỉnh phần inference và transport của ADR-0012; ownership/replay/checkpoint giữ nguyên.

## Context

Hai logical agents trước chạy tuần tự. Intelligence phải xong trước khi dựng prompt Defense,
nên không thể chạy hai request đó song song mà vẫn dùng cùng decision. Phiên đang có ghi nhận
11,547 và 13,297 giây cho turn, mỗi inference khoảng 5–6 giây. SQL ở US East cũng nằm trên
đường chờ. Việc chỉ tách final save chưa làm text xuất hiện sớm trong quá trình model sinh.

Smoke tìm được output thêm `manipulation_hypotheses.0.note`, khiến Pydantic extra=forbid trả
lỗi chung. Bộ lọc cũ cũng xử lý chưa đúng câu phủ định có hai động từ như “Không chia sẻ hoặc
cung cấp OTP”. Giới hạn input cũ so byte với tên cấu hình tokens, từ chối context quá sớm.

## Decision

`ORCHESTRATION_MODE=joint` là mặc định. Một inference trả `JointTurn`, gồm các field Defense
và intelligence. Hai trách nhiệm logic vẫn được giữ, nhưng chia sẻ một lần sinh. Engine kiểm tra
exact excerpts, evidence IDs, coverage, câu hỏi lặp và safety; policy quyết định action/status
bằng code. Model không có quyền thực hiện giao dịch. Mode sequential vẫn có để đối chiếu.
Đây là EXTENSION cho product, không là kiến trúc nguyên bản hay experimental reproduction.

Gateway dùng DeepSeek Chat Completions với thinking disabled, stream=true và include_usage.
`message` đứng đầu JSON. Parser chỉ lấy string này, giữ các field phân tích khỏi stream text.
Engine buffer câu hoàn chỉnh, kiểm tra safety rồi publish draft. GET request status với Accept
text/event-stream trả event text (snapshot text đã kiểm tra) và done (result đã lọc theo quyền).
Client dùng fetch stream có Bearer header, hỗ trợ JSON/poll fallback và recovery GET. Ngắt kết
nối không gọi lại paid inference. Final validation có thể từ chối và thay draft bằng lỗi rõ ràng.
Draft chưa là assessment cuối; kiểm tra safety bằng rule không chứng minh mọi câu đúng về ngữ nghĩa.

Adapter output chỉ loại metadata dư khi toàn bộ lỗi là extra_forbidden; ghi đường dẫn field
vào output_adapter timeline. Không điền field bắt buộc, sửa enum, bỏ finding sai hoặc sửa excerpt.
Schema và grounding vẫn fail khi dữ liệu có lỗi khác. Không âm thầm repair ở shared provider.
Email redactor có độ dài regex bị chặn và không scan khi thiếu @; tránh thời gian backtracking
trên một token Unicode rất dài trước khi đưa dữ liệu sang model.
Prompt giới hạn output và yêu cầu financial signals khi có chuyển tiền/phí/credentials rõ ràng;
không dùng hết giới hạn signals chỉ cho threat/secrecy/impersonation.

Các phần được tách khỏi đường chờ câu trả lời gồm final snapshot và usage settlement. Settlement
task được theo dõi và drain lúc shutdown; SQL reservation bảo thủ vẫn ghi trước inference. Lỗi
settlement giữ reservation bảo thủ và tăng accounting_failures, không bỏ kiểm soát chi phí.
Quota upsert giảm query, các scopes trong cùng transaction rollback cùng nhau.

Rate limit native mặc định dùng MemoryRateLimiter có tối đa 20.000 keys/phút. Một worker cập
nhật đồng bộ không await nên check/increment atomic trong event loop. Giới hạn 60 mutations/phút
mỗi visitor/session và 600/phút mỗi IP dùng chung Personal/Sandbox. Khởi động lại reset frequency
window. `RATE_LIMIT_BACKEND=database` giữ phương án SQL. **Ngân sách tiền, usage reservations và
global inference concurrency luôn ở SQL**, không đổi theo rate_limit_backend. Startup production
verify schema và warm ba SQL connections trước khi nhận traffic. Không tăng replica/workers.

## Context và compatibility

- Text và external_conversation tối đa 64.000 ký tự mỗi field; UI và API cùng giới hạn.
- Body tối đa 524.288 bytes, kiểm tra cả Content-Length và bytes thực kể cả chunked.
- `LLM_MAX_INPUT_BYTES=262144` giới hạn toàn bộ serialized prompt, evidence và schema mỗi call.
  Đây là giới hạn ứng dụng theo UTF-8 bytes, không là tokenizer hoặc context window của model.
- `LLM_MAX_INPUT_TOKENS` cũ giữ để đọc config tương thích, không còn làm byte guard. Không âm
  thầm cắt evidence khi vượt giới hạn; trả context_limit để người dùng chọn mở phiên khác.
- Evidence gửi đầy đủ với ID/type/content. Ba assistant messages gần nhất hỗ trợ hiểu câu hỏi
  trước; user text đã nằm trong evidence nên không nhân đôi bằng full message history.
- Joint output tối đa 2048 tokens. Sequential giữ giới hạn 1536/512. Model ID giữ nguyên.
- Default synchronous HTTP clients vẫn dùng cùng orchestration config và chờ final save;
  không dùng Prefer vẫn nhận 201/200. Schema input mở rộng tương thích dữ liệu cũ.

## Consequences

Giảm hai inference xuống một và cho thấy text trước khi structured report hoàn tất. Một output
đồng thời vẫn có thể sai; policy độc lập không là lớp model verifier thứ hai. Smoke nhỏ và schema
checks chưa chứng minh chất lượng production. Memory cache/rate limiter hiện chỉ hỗ trợ một worker.
Forced kill có thể mất task/final output chưa commit. Không có durable queue hoặc public scale SLO.

Nguồn chính thức đã đọc [Chat Completions](https://api-docs.deepseek.com/api/create-chat-completion/),
[thinking mode](https://api-docs.deepseek.com/guides/thinking_mode/) và
[model limits](https://api-docs.deepseek.com/quick_start/pricing/). Tham số ứng dụng do dự án chọn.

[Kết quả thực tế và sample provenance](../validation/LATENCY_AND_CONTEXT_REVIEW.md)
