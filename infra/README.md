# Native deployment

Production entry point là Python/Uvicorn chạy trực tiếp trên host theo yêu cầu người dùng.
scammind.service và Caddyfile là templates cho Linux process supervision và HTTPS. Windows local
chạy scripts/start_product.ps1. Các templates chưa được cài vào hosting thực tế.
Xem docs/deployment/NATIVE_DEPLOYMENT.md và production readiness review.
