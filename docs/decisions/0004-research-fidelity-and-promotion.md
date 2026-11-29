# ADR-0004 — Fidelity, traceability và promotion qua evidence

## Status

Accepted — 2026-11-28; policy/template đã có, chưa có method được promotion.

## Context

Paper có thể thiếu prompt, dataset, parameter hoặc code; AI dễ tự hoàn thiện khoảng trống rồi
trình bày như nguồn gốc. Sản phẩm lại cần điều chỉnh, khiến reproduction và extension bị trộn.

## Decision

Phân loại requirement EXPLICIT/INFERRED/UNDISCLOSED/EXTENSION; matrix gắn source locator,
implementation và verification. Phân biệt chưa assessed với undisclosed, paper-reported với
our measured/expected/synthetic và assumptions. Paper packages độc lập; product không import
research implementation. Promotion cần evaluation report và accepted ADR.

## Alternatives

Một implementation duy nhất cho research/product thuận tiện ban đầu nhưng mất fidelity;
chỉ ghi assumptions trong code comment không đủ truy vết; chuẩn hóa schema mọi paper từ đầu
có nguy cơ ép phương pháp vào một mô hình chưa hiểu.

## Rationale

Nguồn gốc và evidence cho phép nhận biết phần thực sự reproduce được, phần dự án thiết kế
thêm và mức tin cậy của quyết định tái sử dụng. Template nhóm tài liệu ngắn để giảm phân mảnh.

## Consequences

Tốn công cập nhật traceability nhưng chỉ trên phần đang làm. Có thể có code tương tự trong bản
reproduction và capability để giữ fidelity/ownership; phải ghi provenance và tránh duplication
không có lý do. Không coi unit tests là evidence hiệu quả chống scam.
