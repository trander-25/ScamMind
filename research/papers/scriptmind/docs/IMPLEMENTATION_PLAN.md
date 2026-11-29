# Implementation plan

Phạm vi: independent research module `scammind-research-scriptmind`, import
`scriptmind_reproduction`, trong uv workspace hiện có. Không sửa CASE/APP domain docs, không
product orchestration, API thật, GPU inference, training, human experiment hoặc model weights.

## Evidence đã kiểm tra trước code

- ORIGINAL_PAPER: bản ACL 2026.eacl-industry.2, 28 trang/PDF = proceedings pp.11–38; đọc cả A–H.
  PDF người dùng và PDF publisher có SHA-256 trùng nhau. Layout ảnh không trích text được đầy đủ;
  đã xem đủ 28 trang; HTML arXiv v1 chỉ hỗ trợ transcription, không ghi đè bản conference.
- ORIGINAL_CODE: git snapshot 9c8e860e7f447a1b521700c03204153222ba689b, 6 Python files và README,
  không LICENSE/settings.yaml/requirements hoặc dataset; giữ snapshot riêng trong artifacts/upstream.
- Actual dataset: CSID Drive link trả sign-in HTML, chưa tải được splits; không bypass access.
  Ba Law&Order English samples liên quan đã có (3 intent, 8 completion, 3 detection records).
  Full raw case data, SBS annotations và participant measurements chưa được cung cấp.

## Thứ tự thực hiện

1. Metadata/assets manifest/source map/license restrictions và paper/code discrepancies.
2. Native keyed/list loader không sửa raw; adapter labels scam/non_scam ↔ vishing/non_vishing;
   statistics/integrity/duplicate checks và case-level leakage chỉ khi identifiers đủ.
3. CSIT input/output/instruction schemas, Table 8 prompt paraphrase, strict/fenced JSON parser,
   shared LLMProvider/FakeLLMProvider, defensive export bỏ next_utterance.
4. SBS annotations/sequence grouping, observed/expected transitions, caller-supplied prediction
   error SD cho Eq.1; Pearson residual independence profile tách riêng, không giả paper SR.
5. Classification metrics với FP count/FP divided by N/FPR tách biệt; stored predictions alignment,
   parse-failure denominator. Judge/human score schemas, fake scores, Pearson/Cohen kappa.
6. Training config/dry-run và optional entrypoint: giữ paper-vs-code params, block missing config;
   không tải weights/train. CSED schemas, descriptive stats/t-test/ANOVA helpers, raw data absent.
7. Lưu đầy đủ numeric results/table provenance, cognitive/UI/privacy knowledge và onboarding.
8. Mock demo, focused tests, targeted Ruff/mypy; sync registry/root architecture/status.

## Tiêu chí verification và giới hạn

Fixture là neutral placeholders, không hướng dẫn lừa đảo hoặc dữ liệu Google/police giả.
Test label mapping, invalid JSON, branch-dependent schemas, missing prediction handling,
denominators, sequence boundaries, statistical hand examples, config blocking và safe adapter.
Không chạy upstream scripts: API clients/import-time effects, model downloads, wandb và training.
Source code không có grant rõ để redistribute nên implementation mới độc lập; không copy nguyên
file/prompt source repo. Dataset research/non-commercial; competition/commercial permission chưa xác minh.

## Provenance

ORIGINAL_PAPER ↔ EXPLICIT; ORIGINAL_CODE là explicit evidence về snapshot, không tự chứng minh
paper; REPRODUCTION ghi fidelity; ADAPTER ↔ EXTENSION tại boundary; EXTENSION ↔ EXTENSION;
UNVERIFIED là chưa xác minh, không tự gán thành INFERRED/EXPLICIT. Mọi assumptions/gaps phải
ghi trong DISCREPANCIES, ALGORITHMS, TRAINING và implementation status.
