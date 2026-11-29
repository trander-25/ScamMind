# Motion dành cho giao diện giám khảo

| Thành phần | Behavior |
| --- | --- |
| Hero copy | Entrance opacity và translateY 15px trong 820ms. |
| Hình khiên | Entrance scale 0,94 → 1 và opacity trong 900ms. |
| Con trỏ | Chỉ khi pointer fine, hover và reduced motion tắt, cập nhật CSS variables tối đa một frame. Dịch hình khiên tối đa 8px mỗi trục. |
| Context card | Hover nâng 3px trong 200ms. |
| Button | Phản hồi hover và press trong 180–230ms. |
| Dialog và bubble | Entrance theo trạng thái mở hoặc tin nhắn mới, 230ms. |
| Request | Loading ring quay trong lúc fetch chưa hoàn tất. Không dùng delay giả trong runtime. |
| Reduced motion | Giảm animation và transition về gần 0, tắt dịch ảnh theo chuột. |

landing-motion.js chỉ quản lý bề mặt hero. Simulator state machine quyết định màn hiển thị theo thao tác và response, với request trạng thái được tách khỏi motion. [Design system](DESIGN.md)
