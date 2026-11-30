# Git release và deployment workflow

Quy tắc user ngày2026-11-30, áp dụng từ lần deploy VPS đầu tiên.

1. Làm việc trên `develop`, giữ/bảo toàn user diff.
2. Khi user yêu cầu push: commit changes, push `develop`; merge vào `main`, push `main`.
   Ưu tiên fast-forward khi lịch sử cho phép; không force-push hoặc reset branch.
3. `main` là deployment branch. Git push/merge **không** tự triển khai.
4. Chỉ khi user yêu cầu deploy/redeploy: SSH, kiểm trạng thái/diff VPS, pull main, sync locked
   dependencies/build UI phù hợp, validate config, restart service và smoke nhỏ.
5. Không cron/git webhook/GitHub Actions tự pull hoặc deploy; không Docker.

VPS:103.77.243.59, URL:https://scammind.pacevant.live. Source:/opt/scammind;
systemd:scammind.service; proxy:Nginx; product runtime env:/etc/scammind/runtime.env.
Credential operator chỉ nằm local ignored `local/deploy/.env.vps`; không commit/print secrets.
Local `.env` là input để chuyển runtime configuration, không copy bootstrap/admin DSN hoặc SSH
password vào service environment. Runtime key/model/budget/usage ledger giữ nguyên trừ thay đổi
được user yêu cầu; không reset counters. Partner keys không đưa vào browser.

Mỗi deploy ghi source commit, smoke thực sự đã chạy, hạn chế và rollback instructions trong
deployment report. Root access được user cấp cho provisioning, nhưng application chạy user
`scammind` với một worker và budget/resource guards hiện hữu.

Đợt hiện tại user cho phép dừng web PaceVant cũ để tiết kiệm compute. Giữ code/config/DB cũ,
không xóa project hay dữ liệu không liên quan. Không tự bật lại hoặc thay nội dung ứng dụng cũ.
