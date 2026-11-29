# Nguồn và quyền sử dụng tài nguyên

| Nhóm | Nguồn | Trạng thái sử dụng |
| --- | --- | --- |
| Screenshot và snapshot MoMo | [MoMo TechDay 2026](https://techday.momo.vn/index.html) | Bản chụp tham chiếu cục bộ. Không xác định được quyền phân phối trong phạm vi khảo sát. |
| CSS, WOFF2, SVG, WebP, JPG từ mạng | URL cụ thể, MIME, filename và byte count tại `assets/manifest.json` | Tài nguyên nhận diện và tài nguyên đối tác giữ trong thư mục nghiên cứu local. URL công khai chỉ xác nhận khả năng truy cập. |
| Tài nguyên `decision-shield.webp` | ImageGen, tạo cho ScamMind bằng mô tả văn bản, 29/11/2026 | Key visual riêng của sản phẩm. Tối ưu từ PNG thành WebP 960×960, khoảng 67 KiB. |
| Be Vietnam Pro | [Fontsource package](https://www.npmjs.com/package/@fontsource/be-vietnam-pro/v/5.3.0), [upstream](https://github.com/bettergui/BeVietnamPro), 5.3.0 | SIL Open Font License 1.1. Mười subset WOFF2 (400/500/600/700/800 × Latin/Vietnamese) đi cùng thông báo và bản giấy phép `apps/web/media/OFL-Be-Vietnam-Pro.txt`. |
| Glyph thương hiệu và icon ngữ cảnh | SVG inline tự vẽ trong `apps/web/index.html` | ScamMind artwork; tên MoMo chỉ xuất hiện để ghi rõ sự kiện tham gia. |

`.gitignore` loại `assets/`, `screenshots/`, `snapshots/` và đầu ra Playwright MCP dưới `local/techday-audit/`. Submission allowlist chỉ lấy tài liệu phân tích, token JSON và production art/font trong `apps/web/media`. FastAPI phục vụ `apps/web` tại `/assets`. Tệp tham chiếu nằm ngoài web root.

Medium/semibold 500/600 được lấy từ Google Fonts CSS API cho family Be Vietnam Pro ngày 29/11/2026, cùng SIL OFL 1.1 đã kèm. Không lấy font MoMo độc quyền.

Ngày 30/11: runtime giữ sáu font files 400/600/700, bỏ 500/800; license OFL không đổi.
Thêm 11 Lucide Static glyphs từ 1.84.0, integrity SHA-512 kiểm với npm registry; notice ISC/MIT
giữ nguyên tại apps/web/media/LICENSE-Lucide.txt. Không phân phối package icon đầy đủ.
