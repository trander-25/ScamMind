# ScamMind design reference dành cho giám khảo

Runtime ngày 30/11 dùng [Design System](../../docs/frontend/DESIGN_SYSTEM.md), tokens.css và components.js/css. Bảng dưới giữ snapshot tham chiếu ngày 29/11; không là bảng cấu hình runtime mới.

Phiên bản 29/11/2026 tập trung vào hiểu sản phẩm và thử luồng thanh toán. Primary magenta, typography và nhịp spacing được tham khảo từ [MoMo TechDay](https://techday.momo.vn/). Logo, icon và hình khiên thuộc ScamMind. [Nguồn tài nguyên](ASSET_LICENSES.md)

## Nguyên tắc theo bề mặt

| Bề mặt | Cách trình bày |
| --- | --- |
| Trang chủ | Hero có tên sản phẩm, tagline và CTA chính mở Simulator. Sáu phần ngắn giải thích vấn đề, context levels, defense loop, hai trải nghiệm và research. |
| Trợ lý AI | Chat là vùng thao tác chính. Lịch sử bên trái, đánh giá bên phải ở desktop. Metadata và hội thoại bổ sung thu gọn. |
| Mô phỏng giao dịch | PhoneFrame bên trái, scenario selector và vai diễn bên phải. Monitor dưới cả hai vùng. Trên mobile, dùng select trước điện thoại. |
| Developers | Cột đọc tối đa 67rem, sơ đồ luồng, bảng research status, endpoint list và disclosure request examples. |

## Tokens và components

Nguồn runtime nằm ở style.css, landing.css, workspace.css và judge.css.

| Token | Giá trị |
| --- | --- |
| Brand | #a50064 |
| Brand dark | #720944 |
| Ink / muted | #281526 / #65515e |
| Paper / surface | #fff9fc / #ffffff |
| Line | #eddae7 |
| Hero | #39102b → #751447 → #a52c72 |
| Font | Be Vietnam Pro 400/500/600/700/800, tự host; chat 16px/1,7 |
| Body | 16px, line-height 1,55 |
| Container | 80rem, gutter clamp(1rem, 3vw, 3rem) |
| Controls | Hit target tối thiểu 44px cho button/input chính |
| Phone | Rộng tối đa 26rem, bezel 8px, radius 2,6rem |
| Responsive | 68rem thu assessment xuống, 55rem giảm spacing, 42rem đổi mobile layout |

Primary CTA dùng magenta trên bề mặt sáng và trắng trên hero. Secondary CTA có border mảnh và màu chữ brand. Các trạng thái risk có nhãn văn bản, dùng nền ấm khi cần tạm hoãn. Controls có focus ring. Các giá trị tài chính trong ví được gắn nhãn mô phỏng.

## Motion

Hero hiện nhẹ khi tải, hình khiên di chuyển nhỏ theo con trỏ trên thiết bị phù hợp. Context links, controls và dialog phản hồi hover/focus. Phiên bản này dùng ít animation để tập trung vào câu hỏi và quyết định. Loading trong điện thoại chỉ xuất hiện khi request thực đang chạy. [Motion](animations.md)

## Tham chiếu đã khảo sát

Playwright MCP đã chụp nguồn ở 1440×900, 820×1180 và 390×844. Script cuộn tới pixel cuối trang và ghi computed styles. Nguồn dùng Momo Trust Display 400, H1 89,28/80/50,70px theo ba viewport, header fixed 64px và thẻ radius 20px. Các chương luân phiên nền đậm và sáng.

Ảnh và số đo nguồn vẫn ở local/techday-audit/reference, cùng baseline/candidate của các lần chỉnh trước. Phiên bản dành cho giám khảo có ảnh cập nhật riêng ở local/judge-review. [Ảnh simulator desktop](../../local/judge-review/sandbox-1440.png) · [Ảnh simulator mobile](../../local/judge-review/sandbox-390.png)

[Frontend](../../docs/architecture/FRONTEND.md) · [Demo guide](../../docs/DEMO_GUIDE.md) · [Kiểm tra](../../docs/validation/JUDGE_EXPERIENCE_REVIEW.md)
