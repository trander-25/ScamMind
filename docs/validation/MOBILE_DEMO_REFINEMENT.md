# Demo UI refinement — 2026-11-30

Thực hiện trên local `develop`, base `7eaa876`, theo yêu cầu bỏ consent notice/checkbox, tổ chức
lại Tích hợp/footer và sửa trải nghiệm responsive. Chưa commit/push/deploy revision này;
website public vẫn ở deployment main `7eaa876`. Không SSH hoặc thay `.env` trong lượt này.

## Thay đổi thực tế

| Vùng | Behavior hiện tại | Implementation |
| --- | --- | --- |
| Personal | Nhập rồi gửi ngay; bỏ notice/checkbox consent. Enter/Shift+Enter/IME, history, delete, transport giữ nguyên | apps/web/index.html, app.js, i18n.js |
| Simulator entry | Bỏ AI_CONSENT interstitial. Sau hành động kiểm tra, entry yêu cầu AI thì tạo session/gửi lượt đầu ngay; normal/quick screen vẫn theo entry hiện hữu | apps/web/simulator.js |
| Session flags | Client gửi consent=true theo contract hiện hữu; new demo partner_consent=false. Không coi technical flag là bằng chứng informed consent | app.js, simulator.js; không sửa API schema |
| Tích hợp | B2B2C: partner → ScamMind → end user; ownership hai bên; ba bước kết nối. Technical request/SSE/decision/errors trong native details đóng mặc định | index.html, developers.css |
| Footer | Brand/mô tả ngắn, Trải nghiệm, Dành cho đối tác; desktop ba cột, mobile hai nhóm dưới brand. Liên kết thực và VI/EN | index.html, base.css |
| Chat | Vừa visible viewport, composer ở đáy, messages/history scroll nội bộ. Mobile assessment qua dialog; adaptive suggestions cuộn ngang, thu gọn khi thiếu chiều cao | workspace.css, app.js |
| Phone | Desktop fit phần còn lại dưới toolbar; sidebar scroll riêng. Mobile bỏ bezel/status island, phone toàn chiều rộng. Role/assessment mở bằng Tình huống | simulator.css, simulator.js, index.html |
| Navigation | <=55rem hai hàng; visible height <460px một hàng; <=68rem bỏ CTA phụ để không tràn ở kích thước trung gian | base.css, tokens.css |
| Keyboard space | visualViewport height/offset cập nhật --app-height/--app-top; resize/scroll chung một rAF, không reflow khi pinch zoom; innerHeight/100dvh fallback, safe-area padding | app.js, base.css, workspace.css, components.css |

Không tự bật lựa chọn chia sẻ conversation/evidence hoặc đưa role/hidden story/sample answers
vào model. Bỏ report-sharing checkbox trong interstitial đồng thời giữ new demo report sharing
false. Server vẫn kiểm consent/ownership, lọc report theo quyền và giữ partner payment controls.
Đối tác thực tế vẫn chịu trách nhiệm consent theo contract trước khi tạo phiên.

Không đổi Core, DeepSeek/provider, prompt, ngân sách/quota, API schemas, database hoặc payment
policy. UI runtime tiếp tục dùng Integration API và cùng Core; không thêm AI engine/AI verdict giả.

## Responsive review đã thực hiện

Local static preview tại 127.0.0.1:18183, Chrome headless qua Playwright. API routes trong browser
review được chặn bằng **layout fixtures**: scenario inputs từ JSON hiện có và câu trả lời dài có
nhãn nội dung mẫu để quan sát scroll. Các fixtures chỉ nằm trong ignored `local/mobile-demo/`,
không đưa vào product source/runtime và không xác minh khả năng nhận diện lừa đảo.

| Viewport CSS px | Nhóm quan sát |
| --- | --- |
| 1440 × 1000 | Desktop rộng |
| 1280 × 720 | Desktop thấp |
| 1024 × 768 | Desktop/tablet ngang |
| 900 × 900 | Ngay trên breakpoint header |
| 881 × 700 | Sát breakpoint header |
| 820 × 1180 | Tablet dọc |
| 768 × 1024 | Tablet dọc nhỏ |
| 390 × 844 | Mobile dọc |
| 375 × 667 | Mobile thấp |
| 320 × 568 | Mobile nhỏ |
| 844 × 390 | Mobile ngang |

Ở cả 11 kích thước: xem chat empty/long và gửi bằng Enter, phone transfer form, yêu cầu hỗ trợ
đi thẳng qua interstitial đã bỏ, English labels, Integration với technical details đóng/mở.
Kết quả collector: không pageerror; không document overflow chiều ngang; composer và phone
frame không vượt đáy vùng nhìn thấy trong các state đã đo. Direct-help fixture đi qua session/
message ở 11/11 kích thước, không consent screen. Đây là kiểm tra wiring/layout với fixture,
không phải runtime inference hoặc backend acceptance.

Supplementary review trên build cuối: Home/footer ở 320×568 và 820×1180 không tràn ngang,
footer đọc hết được; history drawer mở/đóng bằng Escape; Situation dialog đóng bằng Escape,
đổi sang desktop trả cùng sidebar node về layout, đổi route đóng dialog và khôi phục page scroll.
Không console error/pageerror trong lượt supplementary. Collector đầu tiên có selector header
không duy nhất vì CTA cùng route; đã sửa selector vào nav rồi chạy lại thành công, không sửa app
để che lỗi collector.

Đã xem trực tiếp PNG của chat nhỏ/long, phone mobile/landscape/desktop thấp, Integration desktop/
mobile English, Home/footer mobile và keyboard-space emulation. Artifacts ignored:
`local/mobile-demo/review.json`, `interaction-review.json` và PNG tương ứng.

Keyboard-space fixture mô phỏng visualViewport 390×308 khi layout viewport vẫn 390×844;
composer nằm trong vùng nhìn thấy. Đây **không phải bàn phím vật lý/thiết bị thật**. Chưa kiểm
Safari/iOS/Android thật, browser chrome collapsing hoặc mọi tổ hợp zoom/font hệ thống.
Nguồn API đã đối chiếu: [MDN VisualViewport](https://developer.mozilla.org/en-US/docs/Web/API/VisualViewport).

## Source/build checks

- `node scripts/build_frontend.cjs`: đạt. Dist được build lại, không commit generated output.
- Scoped ESLint: `node scripts/frontend/node_modules/eslint/bin/eslint.js apps/web/app.js apps/web/simulator.js apps/web/i18n.js`: đạt.
- `git diff --check`: đạt sau khi bỏ blank line thừa ở cuối tokens.css.
- Không chạy test suite, backend smoke, paid inference, SQL, benchmark, Lighthouse hoặc load test.

| Build output | Bytes | Gzip bytes (zlib, không phải wire measurement) |
| --- | ---: | ---: |
| client.js | 44.150 | 15.397 |
| boot.js | 268 | 200 |
| simulator.js | 27.492 | 9.396 |
| simulator-scenarios.js | 200 | 156 |
| style.css | 63.648 | 12.073 |
| index.html | 41.440 | 10.703 |

Không dùng các kết quả này để tuyên bố latency/quality/security production. Deployment smoke
cũ ở [VPS report](VPS_DEPLOYMENT_2026-11-30.md) chỉ áp dụng version được ghi trong report đó.
Quy tắc push develop → merge/push main và chỉ deploy khi user yêu cầu tiếp tục áp dụng theo
[Git workflow](../deployment/GIT_RELEASE_WORKFLOW.md).
