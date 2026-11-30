# Product surface và viewport phone — 30/11/2026

Yêu cầu mới: bỏ Tắt hiệu ứng để tự bật, phone luôn fit màn hình, trang chủ dùng ảnh nền phù hợp,
bỏ chapter Từ nghiên cứu đến trải nghiệm phòng vệ và danh sách paper/link đi kèm. Chỉ sửa UI.

## Implementation hiện hành

- Gỡ `#ambient-toggle`, manual pause state và CSS điều khiển. Ambient tự chạy khi đang thấy
  trên trang chủ; vẫn dừng khi hidden/offscreen/route khác và giảm motion theo hệ điều hành.
- Giữ scroll reveal opacity750ms/transform900ms, hover140–220ms và pointer interaction hiện có.
- Gỡ toàn bộ research chapter khỏi HTML và CSS tương ứng. Research packages/docs không đổi.
- Hero dùng ảnh nền mới `apps/web/media/hero-ribbon.webp`, background cover; conversation art
  vẫn là layer riêng. Heading/CTA là HTML thực, có Việt/Anh và focus; không nhúng chữ/nút trong ảnh.
- PhoneFrame là flex column, chrome không shrink, screen flex1/min-height0 và cuộn bên trong.
  Chiều cao stage theo 100svh trừ header, toolbar thực và khoảng thở24px; tối đa46rem, tối thiểu10rem.
  Toolbar ResizeObserver cập nhật CSS variable khi font/ngôn ngữ/width thay đổi; không gọi API.
  Desktop sticky phone khi đọc tình huống/assessment. Mobile đặt phone trước các thông tin phụ.
  Money type dùng container units để không tách ký hiệu tiền ở màn hình hẹp.
- Với viewport cực thấp, phone vẫn cần chrome và nội dung cuộn; không cam kết mọi form đều
  hiện đầy đủ cùng lúc. Khi bàn phím ảo mở, browser đưa input vào vùng nhìn thấy và screen cuộn.
  Bàn phím trên thiết bị thật chưa được xác minh trong lượt này.

## Asset provenance

Built-in `image_gen` qua skill imagegen, không dùng CLI/API fallback hoặc secret của dự án.
PNG gốc: `exec-fbe8ad57-2388-42d1-b537-b8d940133751.png`, giữ dưới Codex generated_images ngoài repo.
Ảnh1817×866; encode bằng FFmpeg libwebp quality82/compression6, không đổi bố cục. WebP30.700 bytes.
Artwork gốc riêng cho ScamMind, không lấy embedded/proprietary assets MoMo. Không thêm dependency.

Prompt cuối đã dùng:

```text
Use case: stylized-concept. Asset type: original production website hero background for ScamMind, a fintech conversation safety product. Create a sophisticated ultra-wide 21:9 landscape background, no text, no logos, no letters, no symbols, no interface, no readable bank cards. Premium art direction inspired by polished glass and folded satin materials, not a flat CSS gradient. The left 45 percent is very quiet deep plum (#430425 toward #2e0319) with generous empty dark space for overlaid white website headings. Across the right two thirds, a single elegant flowing magenta translucent glass ribbon curves in a broad protective arc, with soft satin-like surfaces, restrained frosted pale-pink highlights, fine specular rim light, layered depth and refined studio lighting. Palette magenta #a50064, #d42a87, warm pink #ff8aca, very pale #fee5f6; harmonize transitions, no blue or purple. Place visual weight to the right and lower right, with a bright but soft far-right atmosphere, keep center-left dark. The silhouette should feel fluid, tactile, optimistic, carefully composed like a premium financial technology campaign. The curved ribbon is large-scale background architecture, no small particles or busy decoration, no stock-photo people, no smartphones, no shield icon, no chat bubbles (a separate original chat-bubble artwork will be overlaid in the website). Crisp high-quality 3D materials, smooth surfaces without grain or noise. Full bleed, no frame. This is an original background, do not imitate any brand's logo or proprietary artwork.
```

## Công việc thực sự đã thực hiện

Build thành công qua `node scripts/build_frontend.cjs`. Chụp/xem homepage và phone tại
1440×900, 820×1180, 390×844, 320×760, 844×390; có phone tiếng Việt/Anh và màn chọn người nhận,
không gửi kiểm tra AI. Sửa qua render: money ở320px từng xuống dòng ký hiệu tiền, đã dùng
container type scale và nowrap. Artifacts authoring ở `local/product-surface/`, không commit.

Chỉ dùng static-only authoring preview port18183 đang có; không khởi động lại backend,
không sửa SQL/env/LLM/session/auth và không cung cấp fake responses. SQL timeout ghi từ lượt
trước chưa được kiểm tra lại. Không chạy test suites, lint/typecheck, detector, audit, benchmark
hoặc live inference. Screenshots không chứng minh end-to-end operation hoặc production FPS.
