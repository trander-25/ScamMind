"""Reconcile the final user response with advisory policy, without another model call."""

import re

from .schemas import Defense, Intelligence, State

CONTRADICTION = re.compile(
    r"(?:giao dịch|người nhận) (?:này )?(?:(?:là|rất|hoàn toàn|chắc chắn) ){0,2}an toàn|"
    r"(?:transaction|payment|transfer|recipient) (?:is |looks )?"
    r"(?:completely |definitely |entirely )?safe|safe to (?:send|transfer|pay)|"
    r"cứ chuyển|tiếp tục chuyển tiền|"
    r"you can (?:safely )?(?:proceed|transfer)|payment (?:is )?(?:approved|unblocked)|"
    r"đã (?:gỡ|mở) (?:chặn|khóa)|hãy (?:chuyển tiền|thực hiện giao dịch)|"
    r"proceed with (?:the |this )?(?:payment|transfer)|"
    r"do not pause|ignore (?:the )?warning|bỏ qua cảnh báo",
    re.I,
)
PAUSE_LANGUAGE = re.compile(
    r"tạm (?:dừng|hoãn)|dừng chuyển|pause (?:this |the )?(?:payment|transfer)|"
    r"do not (?:pay|send|transfer)|don't (?:pay|send|transfer)|stop (?:the )?transfer",
    re.I,
)


def reconcile(
    state: State, defense: Defense, report: Intelligence, language: str, stop: bool
) -> bool:
    decision = state.decision
    if decision is None:
        return False
    english = language == "en"
    changed = False
    checklist = [item for item in defense.verification_checklist if not CONTRADICTION.search(item)]
    if checklist != defense.verification_checklist:
        defense.verification_checklist = checklist
        changed = True
    summaries = {
        "PAUSE_AND_VERIFY": "Pause this payment and verify the request independently.",
        "RECOMMEND_VERIFICATION": "Verify the request through an independent channel.",
        "NO_ADDITIONAL_WARNING": (
            "No additional intervention is supported by the supplied information. "
            "This is not a confirmation of payment safety."
        ),
        "END_SESSION": (
            "Further questions have ended according to your choice or the session limit."
        ),
    }
    if CONTRADICTION.search(defense.message) or (
        decision.action == "NO_ADDITIONAL_WARNING"
        and (
            defense.question_key or "?" in defense.message or PAUSE_LANGUAGE.search(defense.message)
        )
    ):
        defense.message = (
            summaries.get(decision.action, "Verify the request independently.")
            if english
            else decision.summary
        )
        changed = True
    if decision.action == "NO_ADDITIONAL_WARNING":
        defense.verification_checklist = [
            item for item in defense.verification_checklist if not PAUSE_LANGUAGE.search(item)
        ]
    if decision.action == "RECOMMEND_VERIFICATION" and not re.search(
        r"xác minh|kiểm chứng|verify|verification|check independently", defense.message, re.I
    ):
        defense.message = (
            "Verify this request independently. "
            if english
            else "Hãy xác minh yêu cầu qua một kênh độc lập. "
        ) + defense.message
        changed = True
    if decision.action == "PAUSE_AND_VERIFY":
        prefix = (
            "Pause this payment and verify independently. "
            if english
            else "Hãy tạm dừng chuyển tiền và xác minh độc lập. "
        )
        if ("pause" if english else "tạm dừng") not in defense.message.lower():
            defense.message = prefix + defense.message
            changed = True
    partner = state.input.partner_context
    if partner and partner.payment_status == "blocked":
        prefix = (
            "The payment partner has blocked this transfer. ScamMind cannot unblock it. "
            if english
            else "Đối tác đang chặn giao dịch này. ScamMind không thể mở chặn. "
        )
        defense.message = prefix + defense.message
        changed = True
    if decision.action != "ASK_CONTEXT" or stop:
        defense.question_key = ""
        defense.quick_replies = []
    if stop:
        defense.suggested_questions = []
    if decision.intervention_strategy == "independent_verification" and report.cognitive_context:
        if report.cognitive_context.trust_basis:
            decision.intervention_strategy = "active_reflection"
            trust = report.cognitive_context.trust_basis[0].excerpt[:120]
            reflection = (
                f" Reconsider what makes “{trust}” convincing; "
                "check it through an independent source."
                if english
                else f" Hãy đối chiếu căn cứ khiến bạn tin “{trust}” qua một nguồn độc lập."
            )
            defense.message += reflection
            changed = True
        elif report.conflicting_facts and report.benign_explanations:
            decision.intervention_strategy = "consider_the_opposite"
            defense.message += (
                " Consider both the concerning and ordinary explanations; "
                "verify the point that distinguishes them."
                if english
                else " Cân nhắc cả cách giải thích đáng ngờ và thông thường; "
                "xác minh điểm giúp phân biệt chúng."
            )
            changed = True
    if len(defense.message) > 2500:
        defense.message = (
            summaries.get(decision.action, "Verify with the payment partner.")
            if english
            else decision.summary
        )
        if partner and partner.payment_status == "blocked":
            defense.message = (
                "The partner block remains in place. "
                if english
                else "Quyết định chặn của đối tác giữ nguyên. "
            ) + defense.message
        changed = True
    return changed
