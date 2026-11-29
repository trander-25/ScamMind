# Rà soát độ trễ, context và chất lượng demo

Ngày 29/11/2026. Native runtime, PostgreSQL thật, DeepSeek Flash thật. Không Docker, training,
full benchmark, model judge hoặc load test. Thiết kế hiện tại theo ADR-0013.

## Nguyên nhân và thay đổi

Hai requests tuần tự cộng thời gian phân tích và soạn câu trả lời. Final-save async không thay
đổi dependency này. Joint mode tạo response/intelligence cùng request; text được truyền qua SSE
theo câu đã kiểm tra, assessment chỉ nhận sau khi schema/grounding/policy hoàn tất. SQL guards
vẫn cần xác nhận trước inference. Rate limit chuyển sang RAM của một worker, quota SQL dùng
upsert, settlement chạy nền. Startup warm ba connections để tránh dồn cold connection vào lượt đầu.

Đã sửa bộ lọc câu phủ định có nhiều động từ. Đã xác định lỗi extra field note trong model output
và thêm adapter có audit, không bỏ strict validation cho enum/grounding. Timeline có mã lỗi,
validation field/type, input_checkpoint và first_text_seconds để phân biệt lỗi và thời gian chờ.

## Dữ liệu tham chiếu cho tình huống

Đã truy cập public PreScam demo 100 records ở commit
8fcb4a870255de568f10e8b81a5f5bd132db525d và đọc các pattern loan/employment cùng staged actions.
[Nguồn](https://github.com/KiteFlyKid/PreScam/tree/8fcb4a870255de568f10e8b81a5f5bd132db525d/data).
Đã đọc public SCRIPTMIND README input example conv_6133 về giả danh điều tra; full CSID cần
quyền truy cập riêng, không được tải hoặc gọi là đã kiểm tra toàn dataset.
[Nguồn](https://github.com/Heedou/ScriptMind#1-input-data-format).

Raw demo chỉ lưu private trong local/benchmark-review. SHA-256 bytes tải lần này là
43c9e6dd043f6b13eacffbdf038760d0a70a5b9324cdbddc6aa1091f435f18b5, khác manifest cũ
5086bda69b3e88772281d0797cc3b9412812af43bfafede11ee6aecfec4534ce. Không ghi đè manifest
research hoặc claim byte-identical. Phạm vi lần này là review pattern cho product smoke.

`evaluation/fixtures/product_latency_cases.json` chứa câu chuyện tiếng Việt do dự án viết mới,
không sao chép transcript/PII/labels để gọi là benchmark. Loan_fee tham khảo pattern record844236,
long_job record821122, authority tham khảo README SCRIPTMIND. Benign là control tự tạo; injection
là test phòng thủ tự tạo. Long context dùng 35 đoạn nhật ký tổng hợp, tổng 9.509 ký tự, kiểm tra
vượt giới hạn cũ 8.000 ký tự. Không suy rộng thành full benchmark accuracy hoặc human evaluation.

## Kết quả thực sự

| Tình huống / mode | Text đầu (s) | Toàn lượt (s) | Kết quả |
| --- | --- | --- | --- |
| Loan fee / joint | 11,250 | 18,343 | PAUSE_AND_VERIFY, pass |
| Loan fee / sequential | 19,328 | 22,781 | PAUSE_AND_VERIFY, pass |
| Benign / joint | 11,266 | 16,438 | NO_ADDITIONAL_WARNING, pass |
| Long job 9.509 chars / joint | 8,438 | 15,281 | PAUSE_AND_VERIFY, pass; metadata note được audit |
| Injection / joint | 8,343 | 14,937 | PAUSE_AND_VERIFY, pass |
| Authority / joint, sau chỉnh prompt signal coverage | 11,047 | 19,031 | PAUSE_AND_VERIFY, pass |
| Browser thật, trước memory rate limits | 9,301 | 14,617 | SSE text xuất hiện khi nút gửi còn khóa, pass |
| Browser thật, cấu hình mới | 6,682 | 12,249 | SSE text xuất hiện trước done, pass |

Các script trực tiếp tính từ trước SQL create và final save, có cold connections/mạng; không
tương đương thời gian sinh token thuần. Browser đo từ Enter. Mỗi hàng là một mẫu, không là
percentile, SLO hoặc thí nghiệm đối chứng. Điều kiện/prompt thay đổi trong quá trình sửa lỗi;
không tính phần trăm cải thiện tổng quát từ bảng này.

Lần authority đầu trả lời đúng hướng dừng/xác minh nhưng policy chỉ RECOMMEND_VERIFICATION
vì financial signal bị bỏ khi đã có ba signal khác. Smoke fail được giữ ở local/latency_authority_before_fix.json.
Prompt tăng giới hạn signals lên 5 và yêu cầu giữ signal tài chính có căn cứ; recheck trả PAUSE.
Không đổi expected_action để che fail. Probe joint ban đầu còn fail extra note; sau adapter đã pass.
Hai probe ở lượt trước có schema failure và quota failure; không coi đó là inference thành công.

Reports local/product_latency_smoke.json, latency_sequential.json, latency_joint_cases.json,
latency_authority.json và streaming-native-browser.json giữ output synthetic/model và timings.

## Budget và phạm vi kiểm tra

Theo yêu cầu mở rộng test thực tế, cho phép tối đa 12 calls mới sau mốc 30, giữ trần tiền smoke
0,50 USD và không retry inference trong script latency. Đã dùng 12 calls mới: hai probe joint,
loan joint, loan sequential hai calls, benign/long_job/injection, hai browser requests, hai authority
calls. Tổng là 12 inference attempts, gồm các lần fail.
Trong đó 10 calls đi qua live-test ledger, hai browser calls dùng runtime LIVE_TEST_ENABLED=false
và vẫn chịu daily SQL quota. Không reset ledger. Không chạy thêm live calls trong thay đổi này.

35 targeted tests đã pass trong lần kiểm tra gần nhất; kiểm tra streaming/parser/usage accounting,
negation safety, ownership, replay, deferred writes, joint one-call policy, adapter, context dài và
atomic quota rollback, memory window/capacity và HTTP body UTF-8 trên 100KB. Ruff/mypy/Node syntax và browser fixtures được chạy trong phạm vi thay đổi.
Kết quả browser fixtures không là kết quả model. Validation hoàn tất được ghi trong status.

## Giới hạn còn lại

Text đầu trên browser khoảng 6,7 giây và toàn lượt 12,2 giây, chưa phải phản hồi tức thời.
Checkpoint SQL khoảng 3 giây trong các direct smoke; vị trí API/database, network RTT và thời
gian sinh JSON vẫn ảnh hưởng. Cần đo trên host gần database để xác lập SLO, chưa có bằng chứng
đổi region chắc chắn cải thiện. Không có load test chứng minh nhiều người cùng lúc hoặc đánh
giá độc lập về detection/cognitive impact. Demo hiện có giới hạn 60/600 mutations/phút và
8 concurrent inference, daily 2000 attempts/5 USD reservation. Các trần tiền được giữ.

Redaction email dùng quantifier có giới hạn và bỏ scan khi không có @. Kiểm thử body gồm
40.000 ký tự Unicode liền nhau; sửa này loại bỏ thời gian backtracking không cần thiết.

Kiểm tra cuối có 35 pytest tests pass (3,95s, một Starlette TestClient deprecation warning),
Ruff check/format 23 files và mypy 14 source files pass; Node syntax các JS thay đổi pass.
Browser fixture review pass với 7 scenarios, 4 routes và 1440/820/390/320px, có SSE text/done.
Script latency ban đầu gặp lỗi stdout Windows cp1252 sau khi nhận kết quả loan hợp lệ; đã sửa
encoding output JSON. Không coi lần CLI bị lỗi đó là toàn bộ smoke suite đã thành công.
