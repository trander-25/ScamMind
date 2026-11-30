# ADR-0015 — Cognitive defense và ranh giới B2B2C

Ngày 2026-11-30. Implemented in source; runtime acceptance pending.
Supersede trigger/policy/Sandbox tương ứng trong ADR-0013/0014; giữ transport, checkpoint,
quota, bounded cache/queue, ownership và persistence của các ADR đó.

## Quyết định

ScamMind là Context-Adaptive Cognitive Defense Engine. USP là giúp người dùng nhận diện
thao túng và tự kiểm chứng quyết định. Đối tác sở hữu hạ tầng và quyết định thanh toán.
Không thêm fraud detector, blacklist, tài khoản, sổ cái hoặc infrastructure.

Ba ranh giới trong ứng dụng hiện tại:

- Mock Partner: `apps/api/mock_partner.py` + JSON synthetic fixtures, demo-only, không financial DB.
- Integration API: nhận context, quản lý phiên và trả structured advisory intelligence.
- Core: `pipelines/scammind`, provider/SQL thực hiện hữu, không import Mock Partner hoặc UI.

`Transaction.recipient_status` độc lập `PartnerContext.payment_status`. Chỉ server adapter gắn
trusted context: signed receipt cho demo, X-Partner-Key cho backend đối tác. Public session API
từ chối partner_context và mode partner. Partner key mặc định rỗng/disabled; không đổi `.env`.

## Fast Path và Adaptive AI Path

`resolve_entry` zero LLM: normal không mở phiên; preventive có một câu hỏi tùy chọn. Routine
choices chỉ kết thúc câu hỏi khi chưa có free text hoặc purpose; không whitelist an toàn.
Block/mandatory xét trước skip và routine choices. Hard block không tự gọi AI; user có thể
xin giải thích, nhưng block giữ nguyên. Consent AI processing/storage tách optional report sharing.

Hai UI dùng cùng Engine/messages/SSE. Default một JointTurn mỗi lượt; Intelligence và Defense
là hai trách nhiệm logic, không thêm intent inference. Completeness khác intervention necessity:
ASK_CONTEXT chỉ khi có material gap/reason; missing context, amount, new recipient hoặc
transfer_request đơn lẻ không nâng rủi ro. Có grounded severe cues thì hướng dẫn ngay.

CognitiveContext lưu hoàn cảnh được nói ra với exact quote/evidence ID, không chẩn đoán.
Intervention library/prompt/reconciliation đều EXTENSION; guardrail heuristic không chứng minh
ngữ nghĩa hoặc chất lượng model. Các strategy không có selector riêng chỉ là prompt guidance.

## Payment ownership và tương thích

Demo outcome kiểm receipt, owner, binding reference và durable state. Block/mandatory không
bypass; PAUSE_AND_VERIFY được Mock Partner chọn tạm hoãn theo policy demo, không phải Core khóa
tiền. Không endpoint execute payment. Outcome mock không là bằng chứng ngăn fraud/loss.

Schema mới optional/default, đọc state cũ; hành vi policy v2 thay đổi có chủ đích. Legacy public
sandbox vẫn advisory/untrusted. Không đổi SQL schema. Receipt HMAC domain-separated hạn một giờ,
chứa redacted context và chữ ký, không mã hóa, không phải payment token/chống double-spend.
Không đưa receipt vào URL/log. Session cũ thiếu receipt vẫn đọc/xóa; Replay để demo outcome mới.

Shared partner key là boundary tối thiểu, chưa multi-tenant isolation, partner key lifecycle,
delegated end-user/report authorization hoặc production certification. Cần hoàn thiện trước
rollout thật. Thay Mock Adapter bằng backend đối tác không cần viết lại Core AI workflow.

## Validation

Chỉ source lint/type checking, frontend build và authoring screenshots. Không test suite,
SQL/paid inference/provisioning/deploy/branch change/push. Xem
[review và acceptance pending](../validation/COGNITIVE_DEFENSE_REVIEW.md).

Judge knowledge panel lấy amount, recipient_status, entered purpose và server/fixture payment_status thực tại thời điểm render; không suy ra hóa đơn, conversation hoặc truth chưa được chia sẻ. Các metadata description/known/observe/initialContext không dùng đã bỏ khỏi fixtures.
