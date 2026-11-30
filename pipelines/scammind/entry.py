"""Deterministic cognitive entry routing. Never authorizes a payment or calls an LLM."""

from typing import Literal

from pydantic import Field

from .schemas import Contract, PartnerContext, Transaction

PurposeChoice = Literal["daily", "family", "purchase", "work", "investment", "other"]


class EntryInput(Contract):
    transaction: Transaction = Field(default_factory=Transaction)
    partner_context: PartnerContext
    purpose_choice: PurposeChoice | None = None
    screening_text: str = Field(default="", max_length=2000)
    skip_screening: bool = False
    user_requested_help: bool = False
    language: Literal["vi", "en"] = "vi"


class EntryResult(Contract):
    status: Literal[
        "NOT_REQUIRED",
        "QUICK_SCREEN",
        "SCREEN_COMPLETE",
        "AI_INTERVENTION_REQUIRED",
        "PARTNER_BLOCKED",
        "USER_REQUESTED_HELP",
    ]
    requires_ai: bool
    partner_payment_status: Literal["allowed", "warning", "blocked"]
    can_skip: bool = False
    question: str = ""
    reason: str
    source: Literal["deterministic_entry_policy"] = "deterministic_entry_policy"


def resolve_entry(value: EntryInput) -> EntryResult:
    partner = value.partner_context
    if partner.payment_status == "blocked":
        return EntryResult(
            status="PARTNER_BLOCKED",
            requires_ai=value.user_requested_help,
            partner_payment_status="blocked",
            reason="partner_owns_hard_block",
        )
    if partner.payment_status == "warning" or partner.mandatory_control != "none":
        return EntryResult(
            status="AI_INTERVENTION_REQUIRED",
            requires_ai=True,
            partner_payment_status=partner.payment_status,
            reason="preserve_partner_controls",
        )
    if value.user_requested_help:
        return EntryResult(
            status="USER_REQUESTED_HELP",
            requires_ai=True,
            partner_payment_status=partner.payment_status,
            reason="user_requested_help",
        )
    if not partner.screening_requested:
        return EntryResult(
            status="NOT_REQUIRED",
            requires_ai=False,
            partner_payment_status=partner.payment_status,
            reason="no_cognitive_check_requested",
        )
    if value.skip_screening:
        return EntryResult(
            status="SCREEN_COMPLETE",
            requires_ai=False,
            partner_payment_status=partner.payment_status,
            can_skip=True,
            reason="optional_screening_declined_not_a_safety_verdict",
        )
    # Routine choices only end this optional screen. They never bypass partner controls.
    # Free text or an existing purpose is deliberately escalated rather than whitelisted.
    if value.purpose_choice in {"daily", "family", "purchase"} and not (
        value.screening_text.strip() or value.transaction.purpose.strip()
    ):
        return EntryResult(
            status="SCREEN_COMPLETE",
            requires_ai=False,
            partner_payment_status=partner.payment_status,
            can_skip=True,
            reason="no_additional_context_requested_not_a_safety_verdict",
        )
    if value.purpose_choice or value.screening_text.strip() or value.transaction.purpose.strip():
        return EntryResult(
            status="AI_INTERVENTION_REQUIRED",
            requires_ai=True,
            partner_payment_status=partner.payment_status,
            reason="clarify_provided_context",
        )
    return EntryResult(
        status="QUICK_SCREEN",
        requires_ai=False,
        partner_payment_status=partner.payment_status,
        can_skip=True,
        question="What is this payment for?"
        if value.language == "en"
        else "Bạn đang chuyển tiền cho mục đích gì?",
        reason="optional_purpose_screen",
    )
