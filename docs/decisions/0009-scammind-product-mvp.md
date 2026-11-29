# ADR-0009 — ScamMind product adaptation

Status Accepted cho implementation MVP theo master prompt ngày 2026-11-29. Quyền mở product
scope đến từ yêu cầu trực tiếp người dùng. Promotion này chấp nhận thiết kế phương pháp vào
product experiment, còn scientific performance và public production rollout cần validation.

Chọn modular monolith với API root tại apps/api và business composition tại pipelines/scammind.
Runtime sử dụng shared contracts/provider protocol, không import paper code. CASE truyền cảm hứng
hai trách nhiệm extraction/interview. Product đánh giá lại từng lượt là EXTENSION. SCRIPTMIND,
PreScam và Alignment chỉ góp prompt-based qualitative assessment. Original research schemas giữ
trong package của paper. Product state dùng schema riêng, không adapter đổi CASE scam outcome
thành pre-transaction probability.

Frontend cùng origin dùng native HTML/CSS/JavaScript. PostgreSQL JSON snapshot giữ state và các
logical entities, ledger/request/counter tách bảng để có atomic updates. Mỗi inference attempt
reserve budget trước HTTP. Ledger giữ reservation bảo thủ nếu usage không xác định. Version đầu
không refund counter, do đó quota có thể hết sớm hơn usage thực tế. Daily cap và live lifetime cap
được ghi bền vững. Global concurrency semaphore hiện chỉ hiệu lực trong mỗi process.

Verification hiện có targeted offline tests và database smoke. Live inference bị 401. Không suy
ra hiệu quả nghiên cứu hoặc cognitive impact từ các checks này. Có thể rollback product bằng
cách ngừng apps/api mà không đổi các research package.
