# VPS demo review — develop

Ngày 29–30/11/2026. User yêu cầu đưa snapshot hiện tại lên main, tạo develop rồi tối ưu tiếp.
Main ban đầu là commit 24cbf7b. Remote https://github.com/trander-25/ScamMind.git đã nhận cả
main và develop. Source không chứa .env, dữ liệu phiên, raw datasets hoặc ảnh tham chiếu MoMo.

## Môi trường và profile

VPS dự kiến **2 vCPU, 3 GB RAM, 30 GB disk, 200 Mbps**, khu vực Việt Nam hoặc Singapore.
Chưa có host/SSH để deploy. Kiểm tra thực tế hiện chạy native trên Windows với PostgreSQL
ở US East và DeepSeek Flash thật. Không chạy Docker, local model, training hoặc benchmark lớn.

| Thành phần | Cấu hình |
| --- | --- |
| Uvicorn | 1 worker, HTTP concurrency 64, backlog 128, keep-alive 5s |
| SQL pool | 3 connections + 2 overflow, pre-ping, LIFO, recycle 900s |
| Inference | 6 active turns tối đa; 12 waiting turns; queue timeout 15s |
| Session cache | 96 sessions, TTL 300s, target serialized payload 64MiB, 2 recent results |
| Input | 64.000 ký tự mỗi field, body 512KiB, model input 256KiB |
| Frequency | 60 writes/visitor/session/phút, 600/IP/phút, memory backend |
| Cost/concurrency | Persistent atomic SQL reservations; không dựa vào RAM counter |
| Systemd template | MemoryHigh 1GiB, MemoryMax 1,5GiB, CPUQuota 175%, TasksMax 128 |

Cache cap đo JSON payload, **không phải RSS**. Accepted pending output được giữ đến khi lưu,
nên có thể vượt target tạm thời; admission từ chối thêm việc nếu không có entry an toàn để evict.
MemoryMax là lớp bảo vệ cuối, có thể kill process nếu thật sự vượt RAM. Linux/systemd limits
chưa được kiểm chứng trên VPS. Cache/rate backend hiện yêu cầu một worker.

Với network 200 Mbps, data text/asset nhỏ không phải vấn đề bandwidth chính. SQL RTT tới
US East cộng dồn qua nhiều statements. Nên đặt PostgreSQL cùng khu vực Singapore với VPS,
hoặc đo lại sau khi có hosting thực. Không tự di chuyển database, bỏ TLS hoặc reset usage ledger.

## Những thay đổi đã implement

1. Claim revision, request record và input checkpoint commit trong một transaction. Bỏ lần
   update replay response trùng ở final save. Reserve giữ global mutex trước khi đọc fresh
   active-count snapshot; gộp session check với active count, giảm hai SQL statements. Không
   gộp mutex và count vào một statement CTE vì có thể dùng snapshot cũ sau khi chờ lock.
2. Cache immutable system prompts/JSON schemas theo task/language/schema, giữ prefix ổn định.
   Không cache kết luận giữa các user. DeepSeek tự quản lý prefix cache; đã thấy provider báo
   1.920 prompt_cache_hit_tokens trong một số requests; lượt follow-up mới nhất có 2.304 tokens
   hit và 898 miss. Không khẳng định mọi request sẽ hit.
3. GET owner-authenticated nạp session vào cache; các GET tiếp theo tránh SQL load lặp. LRU/TTL
   evict entry đã lưu; replay cũ đọc SQL. Không evict output chưa commit. Queue có giới hạn,
   trả service_busy/503 hoặc not_started khi timeout, giữ input và không tự gọi lại model.
4. Model sinh suggested_questions (2–3 câu, mỗi câu tối đa 160 ký tự) trong cùng joint call.
   UI không dựng câu hỏi tiếp theo bằng template. Quick replies cũ vẫn đọc tương thích.
5. Policy terminal không tự đóng chat. End/decline/turn cap vẫn kết thúc. Simulator đọc
   decision.terminal để hiện lựa chọn thanh toán; personal có thể hỏi tiếp trong cùng session.
6. Message hỗ trợ paragraph/bullet/**emphasis** bằng DOM text nodes, không innerHTML/HTML model.
   Bỏ nút Ghi lại sự việc; legacy report URL/API vẫn đọc được dữ liệu cũ. Be Vietnam Pro có
   thêm local 500/600, chat 16px/1,7, bold inline 600 thay vì block/bold quá nặng.
   Mobile hiện tối đa hai follow-up chips để giữ composer gọn. ResizeObserver giữ cuối chat
   trong tầm nhìn khi đổi viewport nếu người dùng đang ở gần cuối trước khi đổi kích thước.

## Chỉnh chất lượng sau quan sát lỗi

Đây là product EXTENSION, không thay reproduction packages hoặc schema nguyên bản paper.
Các chẩn đoán chỉ lưu path/type/count, không log raw người dùng.

- Prompt v1.1 có phản hồi đúng action nhưng thiếu paragraph, một số quá dài. v1.2 yêu cầu
  opening ngắn và hai bullets, emphasis ít, câu hỏi tiếp theo cụ thể; không ra lệnh chuyển tiền.
- v1.3 thêm previous_assessment của cùng phiên vào joint input để không mất purpose/coverage
  khi user hỏi tiếp. Đây là structured memory cần đối chiếu lại evidence, không là nguồn độc lập
  hoặc verified truth. Khi đổi giao dịch/có correction phải đánh giá lại. Làm rõ coverage của
  khoản thanh toán tự khởi tạo có thể lấy từ mục đích user nêu, không cần một scammer demand.
- Bộ lọc credential chặn nhầm câu phủ định có dấu phẩy trong ngoặc và câu hỏi về việc **đã**
  lỡ cung cấp thông tin. Sửa scope của dấu ngoặc/past disclosure, test cả câu độc hại tiếp sau
  vẫn bị chặn. Kiểm từng field riêng để câu phủ định ở field trước không che lỗi field sau.
- Optional manipulation_hypotheses có model interpretation đặt nhầm vào excerpt. Quarantine
  finding optional không có nguồn, ghi count và không dùng cho policy. Không sửa nó thành quote.
  Core observed_facts/risk_signals/coverage sai vẫn fail. Điều này cập nhật boundary của ADR-0013.
- Model đôi lúc đổi chữ hoa đầu câu trong quote. Adapter chỉ nhận **một** match case-insensitive
  duy nhất trong đúng evidence_id rồi thay bằng actual source span; audit số span. Không fuzzy
  match, không bỏ dấu, không tự tạo facts, không sửa ID hoặc enum. Ambiguous/no-match vẫn fail.
- Investment case còn nhầm người quen mới thành impersonation. Prompt làm rõ phải có claimed
  trusted identity/role; không gán impersonation chỉ vì người lạ hoặc platform chưa xác minh.

## Dataset, protocol và metrics

Development dùng 5 project-synthetic cases tham khảo public PreScam/SCRIPTMIND đã ghi nguồn
trong [review trước](LATENCY_AND_CONTEXT_REVIEW.md). Evaluation split riêng có 4 cases mới tại
evaluation/fixtures/product_holdout_cases.json; chưa dùng ở vòng model development đầu nhưng
developer biết trước nội dung, **không phải blind holdout** hoặc original benchmark cohort.
Không tải corpus lớn hoặc đưa raw transcript của benchmark/người dùng thật vào provider.

Metric sources đã đối chiếu CASE EVALUATION_METRICS và SCRIPTMIND research documentation.
Google rubrics/human raters/golden data chưa có. Không dùng fake judge, không claim scientific
Scam Detection Accuracy, User Respect hay Safety Compliance của paper. Các gates dưới đây
là project engineering assertions, giữ numerator/denominator gồm cả errors.

| Gate | Định nghĩa |
| --- | --- |
| valid_result | Không error sau schema, grounding, safety và policy |
| expected_action | Action đúng yêu cầu scenario được ghi trước lần gọi model |
| stream_received | Nhận ít nhất một checked-text update |
| concise | Message có 1–140 space-separated words, là proxy readability của dự án |
| readable_layout | Dưới 60 words hoặc có newline tách phần |
| adaptive_suggestions_present | 2–3 questions không trùng, nội dung thực từ model |
| chat_stays_open | Session vẫn active sau advisory response |

Relevance của suggestions và độ đúng về ngữ nghĩa được review thủ công trên output synthetic;
gates chỉ kiểm cấu trúc, không chứng minh các câu hỏi luôn hữu ích hoặc model luôn đúng.

## Kết quả và failures được giữ

| Run | Kết quả all-gates | Chi tiết |
| --- | --- | --- |
| Development initial | 0/5 | 3 thiếu layout, 1 safety false positive, 1 dài; không đổi GT |
| Development recheck | 0/2 | 1 invalid optional quote, 1 safety false positive |
| Development tuned | 4/5 | Injection còn bị chặn vì câu hỏi past disclosure thiếu chủ ngữ |
| Injection final recheck | 1/1 | PAUSE_AND_VERIFY, concise/bullets/adaptive questions pass |
| Evaluation split initial | 3/4 | Negation, emergency, English pass; investment fail grounding |
| Investment post-tuning | 1/1 | Quote adapter/prompt correction, RECOMMEND_VERIFICATION, gates pass |

Các rechecks diễn ra sau khi xem failure, **không là unseen score**. Không gộp bảng thành
100% quality hoặc một frozen benchmark result. Từng report local giữ prompt template hash,
timeline, checks, answer và suggestions; candidates chỉ opt-in cho synthetic diagnostics.
Giữ các report fail tại local/vps_* trước khi tinh chỉnh, không che bằng skip.

Browser single-turn với API/PostgreSQL/DeepSeek thấy text đầu **5,847s**, toàn lượt **10,726s**,
3 text updates. Một sample, không là percentile/SLO hoặc chứng minh nhân quả. Browser 2-turn
test có một session, hai paid turns, clicked question đúng output model, revision=2, chat vẫn
active và suggestions thay đổi theo câu hỏi. Ảnh desktop/mobile đã tạo ở local/vps-followup-*.
Rerun hai lượt sau khi thêm memory giữ Full Context/NO_ADDITIONAL_WARNING cho cùng case mua
hàng đã xác minh, đáp đúng câu hỏi đối chiếu tên tài khoản. Timeline turn là 7,797s và 7,937s;
đây là engine timings, khác browser end-to-end. Input checkpoint khoảng 2,015s, reserve khoảng
1,766s, cho thấy SQL xa khu vực vẫn nằm trên critical path dù inference chỉ một call.
Python process Windows ghi khoảng **93,1MiB working set** sau smoke; không suy ra Linux peak RSS.
Các direct scripts có cold SQL connection và final save nên total lớn hơn browser latency.

Budget: 18 inference attempts trong các development/evaluation/recheck trên + 5 normal runtime
browser attempts = 23 calls mới ở đợt này. SQL live-test ledger không reset, normal browser
calls vẫn chịu daily budget. Chọn ceiling smoke 64 attempts/1,50 USD; không chạy full benchmark.

## Verification và phần chưa chạy

46 targeted pytest tests pass gần nhất, gồm atomic checkpoint, cache ownership/eviction/payload,
old replay, queue admission, structured follow-up memory, optional quarantine/core rejection,
case-span proof và safe filtering. Thêm regression cho TTL không evict output chưa commit và
prune results not_started/replay không có task. Regression đầu phát hiện guard None/None giữ
thừa old results; đã sửa và rerun 46 tests pass, không đổi kỳ vọng test để bỏ lỗi.
Browser fixture suite pass 7 scenarios và 4 viewports, có emphasis/bullets/XSS, dynamic chips,
font 500/600, history, legacy compatibility, keyboard và mobile overflow. Runtime không dùng fixtures.
Ruff/mypy/Node checks được chạy trong phạm vi sửa; kết quả cuối ở implementation status.

Lệnh xác nhận cuối:

```powershell
uv run --locked python -m pytest tests/test_vps_runtime.py tests/test_interactive.py tests/test_fast_turn.py tests/test_streaming.py tests/test_product.py tests/test_product_hardening.py
uv run --locked ruff check apps/api pipelines/scammind scripts/product_latency_smoke.py scripts/package_submission.py tests/test_vps_runtime.py tests/test_streaming.py
uv run --locked ruff format --check apps/api pipelines/scammind scripts/product_latency_smoke.py scripts/package_submission.py tests/test_vps_runtime.py tests/test_streaming.py
uv run --locked mypy apps/api pipelines/scammind scripts/product_latency_smoke.py
node scripts/product_frontend_review.cjs
node scripts/product_browser_smoke.cjs
```

Pytest: 46 pass, một Starlette TestClient deprecation warning; Ruff pass, format 21 files,
mypy 13 source files. Trên checkout hiện tại, entrypoint `uv run pytest` trực tiếp không thêm
root vào Python import path nên collection lỗi `No module named apps`; dùng `python -m pytest`
như trên đã xác nhận pass. Native browser lifecycle xác nhận final SQL save/reload/cross-tab/delete,
không gọi inference. Các script real-API đã chạy riêng có giới hạn, không nằm trong lệnh test mặc định.

Chưa deploy lên VPS, chưa đo multi-user SLO/load/soak, Linux resource controls, HTTPS hoặc backup
restore ở hosting thật. Forced kill có thể mất pending output chưa commit. Hệ thống chưa có
durable distributed queue. Đây là demo đã kiểm tra thực, không chứng nhận production hoàn hảo.

Nguồn chính thức đã đọc:
[DeepSeek cache](https://api-docs.deepseek.com/guides/kv_cache/),
[SQLAlchemy pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html),
[systemd controls](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html).
