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


## Saved HTML revision — 30/11/2026

HTML mới do user cung cấp được giữ cục bộ, không đưa original/embedded resources vào web root.
Source hash/scope tại docs/validation/SAVED_HTML_DESIGN_REVIEW.md. Không tái phân phối font
Momo Trust, sponsor logos hoặc ảnh nhân sự từ snapshot.

- conversation-glass.webp: artwork mới tạo riêng cho ScamMind bằng image generation, không
  là asset gốc MoMo; RGBA1080×720, 93.430 bytes. Dùng cho hero và empty state.
- Nunito700 Latin/Vietnamese: tải từ official Google Fonts CSS, OFL tại media/OFL-Nunito.txt;
  upstream https://github.com/google/fonts/tree/main/ofl/nunito. Tổng22.188 bytes.
- decision-shield.webp là artwork hero cũ, đã gỡ khỏi source/runtime; bản cũ còn trong Git history.

- hero-ribbon.webp: background mới riêng cho ScamMind, built-in imagegen ngày30/11/2026;
  không lấy từ MoMo. PNG gốc1817×866 được encode WebP quality82, 30.700 bytes. Prompt và
  provenance tại docs/validation/PRODUCT_SURFACE.md; original giữ ngoài repo dưới generated_images.

- Lora600 italic Latin/Vietnamese: official Google Fonts CSS API, self-host WOFF2 tổng29.128 bytes.
  License nguyên văn tại apps/web/media/OFL-Lora.txt, nguồn
  https://github.com/google/fonts/blob/main/ofl/lora/OFL.txt. Không dùng Momo Trust/Signature.
- Hai PNG quét TechDay/Careers do user cung cấp chỉ để xem bố cục/màu/typographic hierarchy,
  giữ ngoài repo ở Downloads. Không đóng gói ảnh quét, nhân vật, rocket, dice, sponsor logo.
  Pointer verification/link geometry là CSS mới riêng cho ScamMind, không trích hình sao từ nguồn.
