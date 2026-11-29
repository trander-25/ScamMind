from .schemas import Decision, Intelligence, State


def decide(state: State, report: Intelligence, stop: bool = False) -> Decision:
    grounded = {signal.type for signal in report.risk_signals}
    urgent = grounded & {"time_pressure", "threat", "secrecy", "impersonation"}
    financial = grounded & {"upfront_payment", "transfer_request", "credential_request"}
    if state.input.transaction.mandatory_warning or (urgent and financial):
        return Decision(
            risk_level="high",
            assessment_status="risk_indicators_present",
            action="PAUSE_AND_VERIFY",
            terminal=stop,
            summary="Có dấu hiệu cần tạm dừng và xác minh độc lập.",
        )
    if financial or grounded:
        return Decision(
            risk_level="elevated",
            assessment_status="needs_verification",
            action="RECOMMEND_VERIFICATION",
            terminal=stop,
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
    if report.sufficient_context and report.purpose_known and not report.conflicting_facts:
        return Decision(
            risk_level="low",
            assessment_status="no_additional_risk_indicators",
            action="NO_ADDITIONAL_WARNING",
            terminal=True,
            summary="Chưa thấy dấu hiệu bổ sung trong thông tin đã cung cấp. Vẫn cần tự xác minh.",
        )
    return Decision(
        risk_level="unknown",
        assessment_status="insufficient_evidence",
        action="ASK_CONTEXT",
        summary="Cần làm rõ mục đích và hoàn cảnh yêu cầu chuyển tiền.",
    )
