"""Exact Unicode evidence validation and normalization against the working report."""

from collections.abc import Sequence

from scammind_contracts import Conversation, ConversationMessage, EvidenceReference

from .privacy import redact_text
from .schemas import (
    EngagementRound,
    EvidenceSpan,
    KnowledgeStatus,
    PaperStructure,
    PTAction,
    ScamKillChain,
    ScamOutcome,
    ScamReport,
    VerificationIssue,
    VerificationReport,
    VictimResponse,
)


def report_context(report: ScamReport) -> Conversation:
    return Conversation(
        conversation_id=report.report_id,
        messages=(ConversationMessage(message_id="report", role="user", content=report.narrative),),
    )


def locate_quote(report: ScamReport, quote: str, *, after: int = 0) -> EvidenceSpan:
    start = report.narrative.find(quote, after)
    if not quote.strip() or start < 0:
        raise ValueError("verbatim evidence not present at or after required position")
    reference = EvidenceReference(
        conversation_id=report.report_id,
        message_id="report",
        start_char=start,
        end_char=start + len(quote),
    )
    if reference.resolve(report_context(report)) != quote:
        raise ValueError("evidence slice mismatch")
    return EvidenceSpan(reference=reference, quote=quote)


def verify_structure(report: ScamReport, structure: PaperStructure) -> VerificationReport:
    issues: list[VerificationIssue] = []
    if redact_text(structure.model_dump_json())[1]:
        issues.append(VerificationIssue(code="possible_sensitive_output"))
    previous = 0
    seen: set[tuple[str | None, str | None]] = set()
    for i, row in enumerate(structure.engagement, 1):
        if not row.PTs:
            issues.append(VerificationIssue(code="missing_PT", round_position=i))
        if not row.scammer_action or not row.scammer_action.strip():
            issues.append(VerificationIssue(code="missing_action", round_position=i))
        if not row.scammer_action_verbatim or not row.scammer_action_verbatim.strip():
            issues.append(VerificationIssue(code="missing_scammer_evidence", round_position=i))
        else:
            try:
                span = locate_quote(report, row.scammer_action_verbatim, after=previous)
                previous = span.reference.end_char or previous
            except ValueError:
                issues.append(
                    VerificationIssue(code="unsupported_or_reordered_evidence", round_position=i)
                )
        if row.victim_action_verbatim:
            if row.victim_action is None:
                issues.append(VerificationIssue(code="invalid_victim_evidence", round_position=i))
            else:
                try:
                    victim_span = locate_quote(report, row.victim_action_verbatim, after=previous)
                    previous = victim_span.reference.end_char or previous
                except ValueError:
                    issues.append(
                        VerificationIssue(code="invalid_victim_evidence", round_position=i)
                    )
        key = (row.scammer_action_verbatim, row.victim_action_verbatim)
        if key in seen:
            issues.append(VerificationIssue(code="duplicate_round", round_position=i))
        seen.add(key)
    return VerificationReport(valid=not issues, issues=tuple(issues))


def normalize_chain(report: ScamReport, structure: PaperStructure) -> ScamKillChain:
    checked = verify_structure(report, structure)
    if not checked.valid:
        raise ValueError("deterministic structural validation failed")
    rounds: list[EngagementRound] = []
    previous = 0
    for i, row in enumerate(structure.engagement, 1):
        if row.scammer_action is None or row.scammer_action_verbatim is None:
            raise ValueError("missing grounded action")
        evidence = locate_quote(report, row.scammer_action_verbatim, after=previous)
        previous = evidence.reference.end_char or previous
        victim = None
        if row.victim_action:
            victim_evidence = (
                locate_quote(report, row.victim_action_verbatim, after=previous)
                if row.victim_action_verbatim
                else None
            )
            if victim_evidence is not None:
                previous = victim_evidence.reference.end_char or previous
            victim = VictimResponse(
                summary=row.victim_action,
                evidence=victim_evidence,
            )
        rounds.append(
            EngagementRound(
                position=i,
                scammer=PTAction(summary=row.scammer_action, techniques=row.PTs, evidence=evidence),
                victim=victim,
            )
        )
    return ScamKillChain(
        report_id=report.report_id,
        scam_category=report.category,
        initial_contact=structure.initial_contact,
        engagement=tuple(rounds),
        termination=ScamOutcome(
            summary=structure.outcome,
            status=KnowledgeStatus.INFERRED if structure.outcome else KnowledgeStatus.UNKNOWN,
        ),
        provenance=report.provenance,
    )


def grounding_report(report: ScamReport, spans: Sequence[EvidenceSpan]) -> dict[str, object]:
    supported = 0
    for span in spans:
        try:
            supported += span.reference.resolve(report_context(report)) == span.quote
        except ValueError:
            continue
    return {
        "metric_provenance": "EXTENSION",
        "n_spans": len(spans),
        "exact_grounding_fraction": supported / len(spans) if spans else None,
        "limitation": "Exact text support does not verify PT/summary semantic correctness.",
    }
