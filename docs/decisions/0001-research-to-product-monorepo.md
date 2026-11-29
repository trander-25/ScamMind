# ADR-0001 — Research-to-product monorepo và Modular Monolith

## Status

Accepted — 2026-11-28; foundation tổ chức đã áp dụng, product runtime chưa implement.

## Context

ScamMind cần reproduce nhiều paper và lựa chọn thành phần cho sản phẩm mà không mất dấu nguồn
gốc. Repository ban đầu trống, chưa có deployment requirements hoặc hạ tầng bắt buộc.

## Decision

Dùng monorepo, tách research, neutral packages, reusable capabilities, experimental/product
pipelines, applications và evaluation. Chọn Modular Monolith cho hướng triển khai ban đầu;
không tạo services hoặc database trong Phase 0.

## Alternatives

Polyrepo từng paper tăng chi phí đồng bộ contracts; một app chứa tất cả logic làm mờ fidelity;
microservices tạo overhead vận hành khi chưa có nhu cầu isolation/scaling rõ.

## Rationale

Review contract/caller/docs trong một diff, giữ method độc lập và cho phép promotion có chủ
đích. Thư mục chỉ có README khi chưa có trách nhiệm cần code, tránh abstraction sớm.

## Consequences

Phải review import boundaries và ownership; monorepo tự nó không ngăn coupling. Workspace dùng
chung dependency graph, môi trường research xung đột sẽ cần ADR riêng. Chưa cam kết API hoặc UI.
