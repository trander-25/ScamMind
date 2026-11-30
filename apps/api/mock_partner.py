"""Synthetic payment authority for the single-process demo."""

import base64
import hashlib
import hmac
import time
from collections import OrderedDict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, cast
from uuid import uuid4

from pydantic import Field, TypeAdapter

from pipelines.scammind.entry import EntryInput, PurposeChoice, resolve_entry
from pipelines.scammind.safety import redact
from pipelines.scammind.schemas import Contract, PartnerContext, SessionInput, State, Transaction

PaymentStatus = Literal["allowed", "review_required", "temporarily_held", "blocked"]
ReceiverRisk = Literal["green", "yellow", "red", "unknown"]
TransactionRisk = Literal["normal", "suspicious", "high_risk", "unknown"]
DEMO_BALANCE = 25_000_000
ATTEMPT_TTL = 3600
MAX_ATTEMPTS = 4096


@lru_cache(maxsize=1)
def scenarios() -> list[dict[str, Any]]:
    return TypeAdapter(list[dict[str, Any]]).validate_json(
        Path(__file__).with_name("mock_partner_scenarios.json").read_text(encoding="utf-8")
    )


class DemoEntryInput(Contract):
    scenario_id: str = Field(max_length=40)
    attempt_token: str = Field(default="", max_length=20000)
    amount: float = Field(gt=0, le=DEMO_BALANCE, allow_inf_nan=False)
    purpose: str = Field(default="", max_length=2000)
    purpose_choice: PurposeChoice | None = None
    screening_text: str = Field(default="", max_length=2000)
    skip_screening: bool = False
    user_requested_help: bool = False
    language: Literal["vi", "en"] = "vi"


class DemoSessionInput(Contract):
    attempt_token: str = Field(max_length=20000)
    consent: bool
    partner_consent: bool = False


class DemoPaymentInput(Contract):
    attempt_token: str = Field(max_length=20000)


class DemoReviewInput(DemoPaymentInput):
    action: Literal["partner_review", "end_optional_assistance"]
    session_id: str | None = None


class DemoOutcomeInput(DemoPaymentInput):
    action: Literal["complete", "pause", "cancel", "decline", "end"]
    session_id: str | None = None


class DemoPaymentState(Contract):
    status: PaymentStatus
    receiver_risk: ReceiverRisk
    transaction_risk: TransactionRisk
    review_available: bool
    can_end_optional_assistance: bool
    confirmation_ready: bool


@dataclass
class Attempt:
    reference: str
    fixture: dict[str, Any]
    session: SessionInput
    status: PaymentStatus
    expires: float
    session_id: str | None = None
    entry_status: str = ""
    requires_ai: bool = False
    optional_ai: bool = False
    assistance_ended: bool = False
    review_recorded: bool = False
    outcome: str = ""
    final_action: str = ""


class MockPartnerAdapter:
    # Adapter methods run without awaits on the single API worker. The bounded ledger is
    # authoritative until expiry or process restart. Missing attempts fail closed.
    def __init__(self, secret: bytes):
        self.secret = secret
        self.attempts: OrderedDict[str, Attempt] = OrderedDict()

    def encode(self, attempt: Attempt) -> str:
        body = base64.urlsafe_b64encode(attempt.reference.encode()).decode().rstrip("=")
        signature = hmac.new(
            self.secret, b"scammind-demo-attempt.v2:" + body.encode(), hashlib.sha256
        ).hexdigest()
        return body + "." + signature

    def decode(self, token: str) -> Attempt:
        try:
            body, signature = token.split(".")
            expected = hmac.new(
                self.secret, b"scammind-demo-attempt.v2:" + body.encode(), hashlib.sha256
            ).hexdigest()
            if hmac.compare_digest(signature, expected):
                reference = base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)).decode()
                attempt = self.attempts.get(reference)
                if attempt and attempt.expires > time.time():
                    return attempt
        except (ValueError, UnicodeError):
            pass
        raise ValueError("invalid_or_expired_demo_receipt")

    def new_attempt(self, value: DemoEntryInput, fixture: dict[str, Any]) -> Attempt:
        now = time.time()
        while self.attempts and next(iter(self.attempts.values())).expires <= now:
            self.attempts.popitem(last=False)
        if len(self.attempts) >= MAX_ATTEMPTS:
            raise ValueError("demo_attempt_capacity")
        reference = "demo_" + uuid4().hex
        status = cast(PaymentStatus, fixture["payment_status"])
        context = PartnerContext(
            source="mock_partner",
            reference=reference,
            payment_status="blocked"
            if status == "blocked"
            else "allowed"
            if status == "allowed"
            else "warning",
            mandatory_control="none" if status == "allowed" else "verify_with_partner",
            warning_message=fixture["warning_message"][1 if value.language == "en" else 0],
            screening_requested=fixture["screening_requested"],
        )
        session = SessionInput(
            mode="sandbox",
            consent=True,
            trigger=fixture["trigger"],
            partner_context=context,
            transaction=Transaction(
                amount=value.amount,
                purpose=redact(value.purpose),
                recipient_status=fixture.get("recipient_status", "unknown"),
                new_recipient=fixture.get("new_recipient", True),
                behavioral_anomaly=fixture["transaction_risk"] in {"suspicious", "high_risk"},
                mandatory_warning=status != "allowed",
            ),
        )
        attempt = Attempt(reference, fixture, session, status, now + ATTEMPT_TTL)
        self.attempts[reference] = attempt
        return attempt

    def payment(self, attempt: Attempt) -> dict[str, Any]:
        return DemoPaymentState(
            status=attempt.status,
            receiver_risk=attempt.fixture["receiver_risk"],
            transaction_risk=attempt.fixture["transaction_risk"],
            review_available=not attempt.outcome
            and attempt.status in {"review_required", "temporarily_held"}
            and not attempt.review_recorded,
            can_end_optional_assistance=not attempt.outcome
            and attempt.optional_ai
            and attempt.status == "allowed",
            confirmation_ready=not attempt.outcome
            and attempt.status == "allowed"
            and not attempt.requires_ai
            and attempt.entry_status
            in {"NOT_REQUIRED", "SCREEN_COMPLETE", "PARTNER_AUTHORIZATION_PENDING"},
        ).model_dump(mode="json")

    def status(self, value: DemoPaymentInput) -> dict[str, Any]:
        attempt = self.decode(value.attempt_token)
        return {"payment": self.payment(attempt), "outcome": attempt.outcome}

    def entry(self, value: DemoEntryInput) -> dict[str, Any]:
        fixture = next((item for item in scenarios() if item["id"] == value.scenario_id), None)
        if fixture is None:
            raise ValueError("unknown_demo_scenario")
        if not value.amount.is_integer() or value.amount + fixture["fee"] > fixture["balance"]:
            raise ValueError("invalid_demo_amount_or_balance")
        attempt = (
            self.decode(value.attempt_token)
            if value.attempt_token
            else self.new_attempt(value, fixture)
        )
        transaction = attempt.session.transaction
        if (
            attempt.outcome
            or attempt.fixture["id"] != value.scenario_id
            or transaction.amount != value.amount
            or transaction.purpose != redact(value.purpose)
        ):
            raise ValueError("demo_attempt_mismatch")
        if attempt.requires_ai or attempt.session_id or attempt.review_recorded:
            raise ValueError("demo_entry_already_routed")
        context = attempt.session.partner_context
        assert context is not None
        if attempt.status != "allowed":
            result: dict[str, Any] = {
                "status": {
                    "blocked": "PARTNER_BLOCKED",
                    "temporarily_held": "PARTNER_HELD",
                    "review_required": "PARTNER_REVIEW_REQUIRED",
                }[attempt.status],
                "requires_ai": value.user_requested_help,
                "can_skip": False,
                "question": "",
                "source": "mock_partner",
                "reason": "preserve_partner_controls",
                "partner_payment_status": context.payment_status,
            }
        else:
            result = resolve_entry(
                EntryInput(
                    transaction=transaction,
                    partner_context=context,
                    **value.model_dump(
                        include={
                            "purpose_choice",
                            "screening_text",
                            "skip_screening",
                            "user_requested_help",
                            "language",
                        }
                    ),
                )
            ).model_dump(mode="json")
        attempt.entry_status = result["status"]
        attempt.requires_ai = result["requires_ai"]
        attempt.optional_ai = attempt.requires_ai and (
            value.user_requested_help or attempt.status == "allowed" and context.screening_requested
        )
        return {
            "entry": result,
            "attempt_token": self.encode(attempt),
            "partner_context": context.model_dump(mode="json"),
            "payment": self.payment(attempt),
        }

    def reserve_session(self, value: DemoSessionInput, session_id: str) -> SessionInput:
        attempt = self.decode(value.attempt_token)
        if not value.consent or attempt.outcome or not attempt.requires_ai or attempt.session_id:
            raise ValueError("ai_session_not_requested")
        session = attempt.session.model_copy(deep=True)
        session.partner_consent = value.partner_consent
        attempt.session_id = session_id
        return session

    def release_session(self, value: DemoSessionInput, session_id: str) -> None:
        attempt = self.decode(value.attempt_token)
        if attempt.session_id == session_id:
            attempt.session_id = None

    def verify_session(self, attempt: Attempt, state: State | None) -> None:
        if state is None:
            if attempt.session_id is None:
                return
        elif (
            state.session_id == attempt.session_id
            and state.input.partner_context is not None
            and state.input.partner_context.reference == attempt.reference
            and state.input.partner_context.source == "mock_partner"
        ):
            return
        raise ValueError("demo_session_mismatch")

    def review(self, value: DemoReviewInput, state: State | None) -> dict[str, Any]:
        attempt = self.decode(value.attempt_token)
        if attempt.outcome:
            raise ValueError("demo_attempt_closed")
        if value.action == "partner_review":
            if not attempt.review_recorded:
                if attempt.status not in {"review_required", "temporarily_held"}:
                    raise ValueError("demo_review_unavailable")
                attempt.status = attempt.fixture["review_outcome"]
                attempt.review_recorded = True
        else:
            self.verify_session(attempt, state)
            if attempt.status != "allowed" or (
                not attempt.assistance_ended
                and (
                    not attempt.optional_ai
                    or state
                    and (
                        state.processing
                        or (state.decision and state.decision.action == "PAUSE_AND_VERIFY")
                    )
                )
            ):
                raise ValueError("demo_assistance_cannot_be_skipped")
            attempt.optional_ai = attempt.requires_ai = False
            attempt.assistance_ended = True
        if attempt.status == "allowed" and not attempt.requires_ai:
            attempt.entry_status = "PARTNER_AUTHORIZATION_PENDING"
        return {"payment": self.payment(attempt)}

    def outcome(self, value: DemoOutcomeInput, state: State | None) -> dict[str, Any]:
        attempt = self.decode(value.attempt_token)
        self.verify_session(attempt, state)
        if attempt.outcome:
            if attempt.final_action != value.action:
                raise ValueError("demo_attempt_closed")
            outcome = attempt.outcome
        elif value.action == "complete":
            if attempt.status == "blocked":
                outcome = "partner_blocked"
            elif attempt.status != "allowed":
                outcome = "partner_verification_required"
            elif attempt.requires_ai and (
                state is None
                or state.processing
                or state.response is None
                or state.decision is None
                or (state.status != "completed" and not state.decision.terminal)
            ):
                raise ValueError("final_assessment_required")
            elif (
                attempt.requires_ai
                and state
                and state.decision
                and state.decision.action == "PAUSE_AND_VERIFY"
            ):
                outcome = "paused_by_demo_partner_policy"
            elif not attempt.requires_ai and attempt.entry_status not in {
                "NOT_REQUIRED",
                "SCREEN_COMPLETE",
                "PARTNER_AUTHORIZATION_PENDING",
            }:
                raise ValueError("demo_authorization_not_requested")
            else:
                outcome = (
                    "failed_in_demo"
                    if attempt.fixture.get("execution_fails")
                    else "completed_in_demo"
                )
        else:
            outcome = {
                "pause": "user_paused",
                "cancel": "user_cancelled",
                "decline": "user_declined_assistance",
                "end": "assistance_ended",
            }[value.action]
        if outcome not in {"partner_blocked", "partner_verification_required"}:
            attempt.outcome = outcome
            attempt.final_action = value.action
        return {
            "outcome": outcome,
            "attempt_reference": attempt.reference,
            "partner_payment_status": attempt.status,
            "payment": self.payment(attempt),
            "source": "mock_partner",
            "payment_owner": "partner",
        }
