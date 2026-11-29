# Nguồn nghiên cứu và giấy phép

Frontend dùng 11 Lucide Static SVG glyphs chọn từ package 1.84.0 (ISC; một số glyph có nguồn
Feather/MIT). Đã kiểm dist integrity và giữ nguyên notice upstream tại
apps/web/media/LICENSE-Lucide.txt. Không đưa toàn bộ icon package vào runtime. Be Vietnam Pro
WOFF2 tự host theo OFL trong media/OFL-Be-Vietnam-Pro.txt; hero/favicons ScamMind giữ provenance
tại design-reference/momo-techday-2026/ASSET_LICENSES.md. Build/audit tools là devDependencies
pin/lock trong scripts/frontend, không đưa node_modules vào submission/runtime.

Code sản phẩm được tạo với sự hỗ trợ của AI Coding Agent. Các prompt sản phẩm là EXTENSION,
được viết riêng theo phương pháp được công bố. Trích dẫn và phạm vi được ghi trong
`pipelines/scammind/knowledge/research.json` và research integration matrix.

FraudRecon upstream được clone riêng tại `research/papers/fraudrecon/upstream`, commit
`2a7ce10509784661fa1f48a73c4761a7b77192b0`, truy cập 2026-11-29.
Tree không có LICENSE ở root. Quyền phân phối code/prompt/data chưa xác minh.
Submission loại toàn bộ upstream. Product tham khảo decomposition T1–T5 và tự implement.
Không chạy benchmark hoặc NDRR. README upstream mô tả dataset 80K và 24 categories,
product mapping hiện chỉ bao phủ một số signal concepts và có nhãn mất thông tin.

Các paper khác có source/version/rights trong research package tương ứng. Submission
chỉ lấy package metadata, README và tài liệu mapping. Raw/source assets có quyền riêng.

Runtime dependencies sử dụng giấy phép upstream của FastAPI, SQLAlchemy, Psycopg,
HTTPX, Pydantic, certifi, Uvicorn. `uv.lock` pin phiên bản. Khi phân phối binary image,
cần giữ license notices được đóng gói cùng các installed distributions.

Saved-HTML design revision thêm Nunito700 Latin/Vietnamese (OFL notice media/OFL-Nunito.txt)
và artwork conversation-glass.webp tạo mới cho ScamMind. Không phân phối proprietary MoMo
font, logo hoặc nhân sự từ nguồn HTML. Xem docs/validation/SAVED_HTML_DESIGN_REVIEW.md.
