# Dataset, ingestion và manual annotations

P2 [LoveFraud02 v1](https://data.mendeley.com/datasets/kmhvb4x5d8/1), Pamela Faber,
published15July2024, DOI10.17632/kmhvb4x5d8.1, **CC BY4.0**. Public API inventory xác nhận
83 TXT, tổng5,556,226 bytes; publisher cung cấp SHA256 từng file. Original filenames và byte content
giữ nguyên dưới ignored `data/raw/multi_level_alignment/lovefraud02/v1/files/`. Không sửa raw,
không convert inplace, không commit real text. CC BY không xóa privacy/third-party rights.

Corpus January2021–June2024, chats của author với fraudsters; author **posed as a victim** theo
metadata P2. Persona aliases/profession codes không phải verified identities. Source related study
The personal_relationship frame in love fraud (2025) mô tả85documents; P2/P1 xác nhận83 ở version
đang dùng. Không sửa count để khớp publication khác. P1 p3 avg637.67 messages là paper-reported,
không phải thống kê đã đo lại bằng parser này. Không tự công bố full message counts hoặc47 cases.

Data lifecycle:

1. `scripts/acquire_lovefraud.py`: fetch public API metadata/files, fail nếu version/count/hash/size
   không khớp; bounded download; filename path traversal rejected; existing raw hash phải khớp;
   không overwrite divergent file. Lưu acquisition manifest/license/HTTP source metadata riêng.
2. `ingestion.read_lovefraud`: đọc speaker label trên một dòng riêng, các dòng sau là body đến
   label đã map tiếp theo. Giữ physical line-derived message IDs; không có timestamp chuẩn hóa
   trong profile này nên timestamp=null. Structural inspection:78 files decode UTF-8-sig,
   5 files decode cp1252; encoding phải chọn tường minh, không errors=ignore.
   Explicit `speaker_map` xác định A/B. Unmapped preamble hoặc empty block bị reject; unknown
   third-speaker label bên trong body không tự phát hiện được, phải review format/map trước run.
   Không tự đoán mọi alias là scammer hoặc mọi author là user.
3. Manual annotation template chứa conversation ID/source SHA256/request raw messageID/annotatorID,
   status và notes; no-request/nonfinancial/uncertain tách khỏi verified financial request.
   Utility tạo template; reviewer tự đọc local raw để xác định first request. Không detector giả.
4. Cut **trước** boundary raw message, rồi merge consecutive same speaker bằng newline, giữ nguồn.
   Strict rounds A/B, cần even count và đúng speaker order; không reorder timestamps. Default
   reject unmatched edges; config `drop_unpaired_edges` cho phép bỏ leadingB/trailingA tường minh.
   RequestB thường để lại orphanA trước boundary: không ghép orphan đó với request chỉ để đủ cặp.
   Run report lưu edgepolicy và selected source IDs, cho phép audit cửa sổ thực tế.
   Lấy final40 rounds khi đủ. Thiếu40 loại với reason, không pad. Unknown/uncertain annotation
   chưa được đưa vào experiment. Derived data ở ignored `data/interim/multi_level_alignment/`
   hoặc `data/processed/multi_level_alignment/`, reviewer IDs pseudonymous.

Original retained47 caseIDs/boundaries, processed80 utterances/case, user study20 stimuli và non-scam
source chưa tìm thấy trong published artifacts. Manual templates của dự án chưa được annotate;
không gắn nhãn chúng là original annotations. Original dataset không có benign split hoặc official
train/dev/test. Exp1 scam-only descriptive analysis không thể ước tính specificity/false-positive rate.

Native label-block profile có thể cần adapter khác cho export variants; không claim đã parse hoặc
annotate toàn83 files chỉ từ inventory/encoding inspection. Không làm NLP inference toàn
corpus trong task này; chỉ inventory/hash và kiểm tra cấu trúc không lộ nội dung.
