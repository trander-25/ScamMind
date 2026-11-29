# ADR-0006 — SCRIPTMIND independent offline reproduction

- Status: Accepted
- Date: 2026-11-28
- Scope: research/papers/scriptmind, workspace membership và research-only adapter.

## Context

Task yêu cầu đọc full EACL2026 final/source/data, tái hiện khả thi và chuẩn bị tích hợp về sau.
Originalrepo pinned nhưng không LICENSE;full CSID sign-in, actualtraining config/SBS/humanraw data
missing. Paper/code khác labels, LoRAtargets/epochs và chưa rõ FP/FN/SR estimators.

## Decision

Thêm explicit uv member scammind-research-scriptmind, independent implementation dùng shared
contracts/providers và fake default. Snapshotoriginal ở ignored artifacts, không vendor code.
Raw/source/native/canonical contracts giữ riêng;strict parser/ID alignment báo invalid thay
guess. Report cả FP/FN denominators;explicit SD residual và independencealternative có nhãn.

DefensiveAssessment chỉ research label/rationale/reviewed refs, verificationrequired, no continuation
hoặc payment authority;không sharedFraudAssessmentpromotion. Training chỉ schema/config/dry-run,
GPU stack declared riêng optional chưa verified. SciPy optionalextra cho standard stats, default
core vẫn nhẹ. No cross-paper import/product pipeline/live experiment.

## Alternatives và rationale

Copyoriginal source cần quyền chưa có;executeoriginal scripts cóAPI/download/training sideeffects.
Guessmissing params/fullsyntheticdata làm mất fidelity. Tạo sharedrisk schema sớm sẽ gắn false
authority cho research labels. Chọn adapter/paperlocalcontracts giữ provenance và reversibility.

## Consequences

Có offlinecomponentverification, không experimental replication. Resource/license gaps giữblocked;
ANOVAuncorrected không thay GG/bootstrap/JAMOVI. Futuretraining/live/product promotion cần
resources, evaluation và quyếtđịnh mới;không thay default hoặc original reported numbers âm thầm.
