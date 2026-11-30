"""Demo-only partner adapter. Synthetic fixtures and signed receipts, no financial database."""

import base64
import hashlib
import hmac
import json
import time
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, cast
from uuid import uuid4

from pydantic import Field, TypeAdapter

from pipelines.scammind.entry import EntryInput, PurposeChoice, resolve_entry
from pipelines.scammind.safety import redact
from pipelines.scammind.schemas import Contract, PartnerContext, SessionInput, State, Transaction


@lru_cache(maxsize=1)
def scenarios() -> list[dict[str, Any]]:
    return TypeAdapter(list[dict[str, Any]]).validate_json(
        Path(__file__).with_name("mock_partner_scenarios.json").read_text(encoding="utf-8")
    )


class DemoEntryInput(Contract):
    scenario_id: str = Field(max_length=40)
    attempt_token: str = Field(default="", max_length=20000)
    amount: float | None = Field(default=None, ge=0, allow_inf_nan=False)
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


class DemoOutcomeInput(Contract):
    attempt_token: str = Field(max_length=20000)
    action: Literal["complete", "pause", "cancel", "decline", "end"]
    session_id: str | None = None


class MockPartnerAdapter:
    def __init__(self, secret: bytes):
        self.secret = secret

    def decode(self, token: str) -> dict[str, Any]:
        try:
            body, signature = token.split(".")
            expected = hmac.new(
                self.secret, b"scammind-demo-receipt.v1:" + body.encode(), hashlib.sha256
            ).hexdigest()
            if not hmac.compare_digest(signature, expected):
                raise ValueError("invalid_demo_receipt")
            value = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
            if value["expires"] < time.time():
                raise ValueError("expired_demo_receipt")
            return cast(dict[str, Any], value)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError("invalid_or_expired_demo_receipt") from exc

    def encode(self, value: dict[str, Any]) -> str:
        body = (
            base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode())
            .decode()
            .rstrip("=")
        )
        return (
            body
            + "."
            + hmac.new(
                self.secret, b"scammind-demo-receipt.v1:" + body.encode(), hashlib.sha256
            ).hexdigest()
        )

    def entry(self, value: DemoEntryInput) -> dict[str, Any]:
        fixture = next((item for item in scenarios() if item["id"] == value.scenario_id), None)
        if fixture is None:
            raise ValueError("unknown_demo_scenario")
        if value.attempt_token:
            receipt = self.decode(value.attempt_token)
            if receipt["scenario_id"] != value.scenario_id:
                raise ValueError("demo_scenario_mismatch")
            session = SessionInput.model_validate(receipt["input"])
        else:
            index = 1 if value.language == "en" else 0
            context = PartnerContext(
                source="mock_partner",
                reference="demo_" + uuid4().hex,
                payment_status=fixture["payment_status"],
                mandatory_control=fixture["mandatory_control"],
                warning_message=fixture["warning_message"][index],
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
                    behavioral_anomaly=fixture.get("behavioral_anomaly", False),
                    mandatory_warning=fixture.get("mandatory_warning", False),
                ),
            )
            receipt = {
                "scenario_id": value.scenario_id,
                "expires": int(time.time()) + 3600,
                "input": session.model_dump(mode="json"),
            }
        if session.partner_context is None:
            raise ValueError("demo_partner_context_required")
        result = resolve_entry(
            EntryInput(
                transaction=session.transaction,
                partner_context=session.partner_context,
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
        )
        receipt["entry_status"] = result.status
        receipt["requires_ai"] = result.requires_ai
        return {
            "entry": result.model_dump(mode="json"),
            "attempt_token": self.encode(receipt),
            "partner_context": session.partner_context.model_dump(mode="json"),
        }

    def session(self, value: DemoSessionInput) -> SessionInput:
        if not value.consent:
            raise ValueError("ai_processing_consent_required")
        receipt = self.decode(value.attempt_token)
        if not receipt["requires_ai"]:
            raise ValueError("ai_session_not_requested")
        session = SessionInput.model_validate(receipt["input"])
        session.partner_consent = value.partner_consent
        return session

    def outcome(self, value: DemoOutcomeInput, state: State | None) -> dict[str, str]:
        receipt = self.decode(value.attempt_token)
        session = SessionInput.model_validate(receipt["input"])
        context = session.partner_context
        if context is None:
            raise ValueError("demo_partner_context_required")
        if state and (
            state.input.partner_context is None
            or state.input.partner_context.reference != context.reference
            or state.input.partner_context.source != "mock_partner"
        ):
            raise ValueError("demo_session_mismatch")
        status = context.payment_status
        if value.action == "complete":
            if status == "blocked":
                outcome = "partner_blocked"
            elif context.mandatory_control != "none":
                outcome = "partner_verification_required"
            elif receipt["entry_status"] not in {"NOT_REQUIRED", "SCREEN_COMPLETE"} and (
                state is None
                or state.processing
                or state.response is None
                or state.decision is None
            ):
                raise ValueError("final_assessment_required")
            elif state and state.decision and state.decision.action == "PAUSE_AND_VERIFY":
                outcome = "paused_by_demo_partner_policy"
            else:
                outcome = "completed_in_demo"
        else:
            outcome = {
                "pause": "user_paused",
                "cancel": "user_cancelled",
                "decline": "user_declined_assistance",
                "end": "assistance_ended",
            }[value.action]
        return {
            "outcome": outcome,
            "partner_payment_status": status,
            "source": "mock_partner",
            "payment_owner": "partner",
        }
