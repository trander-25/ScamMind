from .schemas import Decision, Intelligence, State


def decide(state: State, report: Intelligence, stop: bool = False) -> Decision:
    """Advisory policy only; completeness is not intervention necessity."""
    grounded = {signal.type for signal in report.risk_signals}
    urgent = grounded & {"time_pressure", "threat", "secrecy", "impersonation"}
    financial = grounded & {"upfront_payment", "transfer_request", "credential_request"}
    partner = state.input.partner_context
    if "credential_request" in grounded or (urgent and financial):
        return Decision(
            risk_level="high",
            assessment_status="risk_indicators_present",
            action="PAUSE_AND_VERIFY",
            terminal=True,
            intervention_required=True,
            intervention_strategy="cognitive_pause",
            summary="Có dấu hiệu cần tạm dừng và xác minh độc lập.",
        )
    meaningful = grounded & {
        "upfront_payment",
        "time_pressure",
        "threat",
        "secrecy",
        "impersonation",
        "credential_request",
        "remote_access_request",
        "payment_to_unlock",
    }
    if meaningful:
        return Decision(
            risk_level="elevated",
            assessment_status="needs_verification",
            action="RECOMMEND_VERIFICATION",
            terminal=True,
            intervention_required=True,
            intervention_strategy="independent_verification",
            summary="Cần xác minh các yêu cầu có căn cứ trong bằng chứng.",
        )
    if stop:
        return Decision(
            risk_level="unknown",
            assessment_status="insufficient_evidence",
            action="END_SESSION",
            terminal=True,
            summary="Kết thúc theo lựa chọn hoặc giới hạn phiên.",
        )
    if partner and (partner.payment_status == "blocked" or partner.mandatory_control != "none"):
        return Decision(
            risk_level="unknown",
            assessment_status="partner_control_unchanged",
            action="RECOMMEND_VERIFICATION",
            terminal=True,
            intervention_required=True,
            intervention_strategy="human_escalation",
            summary="Giữ nguyên kiểm soát của đối tác; liên hệ đối tác để xác minh.",
        )
    if state.input.transaction.mandatory_warning or (
        partner and partner.payment_status == "warning"
    ):
        return Decision(
            risk_level="unknown",
            assessment_status="partner_warning_unchanged",
            action="RECOMMEND_VERIFICATION",
            terminal=True,
            intervention_required=True,
            intervention_strategy="independent_verification",
            summary="Cảnh báo đối tác cần được đối chiếu; chưa đủ căn cứ kết luận thêm.",
        )
    if (
        report.clarification_needed
        and report.clarification_reason.strip()
        and report.missing_information
    ):
        return Decision(
            risk_level="unknown",
            assessment_status="material_context_gap",
            action="ASK_CONTEXT",
            intervention_required=True,
            intervention_strategy="context_acquisition",
            summary="Làm rõ một điểm có thể thay đổi hướng dẫn xác minh.",
        )
    return Decision(
        risk_level="low" if report.sufficient_context and report.benign_explanations else "unknown",
        assessment_status="no_additional_intervention_needed",
        action="NO_ADDITIONAL_WARNING",
        terminal=True,
        intervention_strategy="abstention",
        summary="Chưa có căn cứ cần can thiệp thêm; đây không phải xác nhận giao dịch an toàn.",
    )
