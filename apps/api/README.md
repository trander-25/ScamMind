# Product API

FastAPI composition tại main.py, transport validation, ownership, quota, body/deadline middleware
và OpenAPI. Business logic tại pipelines/scammind. Chạy scripts/start_product.ps1 từ repository root.
Native setup tại docs/deployment/NATIVE_DEPLOYMENT.md, trạng thái tại production readiness review.
Production factory tạo DeepSeekGateway/PostgreSQL thực từ configuration. Test injection chỉ dành
cho targeted offline checks ngoài APP_ENV=production. Routes không import paper implementations.
