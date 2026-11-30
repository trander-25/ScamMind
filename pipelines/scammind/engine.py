import asyncio
import hashlib
import json
import re
import time
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, TypeVar, cast

from pydantic import BaseModel, ValidationError
from scammind_contracts import ConversationMessage, ModelConfiguration, ModelRequest
from scammind_llm_providers.protocol import LLMProvider

from .config import Settings
from .gateway import ProviderUnavailable, provider_metrics, turn_calls
from .interventions import CONTRADICTION, reconcile
from .policy import decide
from .safety import redact, safe_draft, validate_defense
from .schemas import Defense, Evidence, Intelligence, JointTurn, State, TurnInput, identifier
from .storage import QuotaExceeded, Store

OutputT = TypeVar("OutputT", bound=BaseModel)

PROMPTS = Path(__file__).parent / "prompts"


@lru_cache(maxsize=8)
def schema_text(schema: type[BaseModel]) -> str:
    return json.dumps(schema.model_json_schema(), separators=(",", ":"))


def request_fingerprint(turn: TurnInput) -> str:
    serialized = turn.model_dump_json(exclude={"language"} if turn.language is None else None)
    return hashlib.sha256(serialized.encode()).hexdigest()


def turn_has_information(state: State, turn: TurnInput) -> bool:
    transaction = state.input.transaction
    return bool(
        turn.text.strip()
        or turn.external_conversation.strip()
        or turn.end_session
        or turn.decline
        or (
            state.revision == 0
            and (
                transaction.amount is not None
                or transaction.purpose
                or transaction.mandatory_warning
                or transaction.behavioral_anomaly
                or transaction.recipient_status != "unknown"
            )
        )
    )


def grounded(report: Intelligence, evidence: list[Evidence]) -> None:
    sources = {item.evidence_id: item.content for item in evidence}
    coverage = [
        finding for values in (report.context_coverage or {}).values() for finding in values
    ]
    for finding in (
        report.observed_facts
        + report.risk_signals
        + report.manipulation_hypotheses
        + coverage
        + (report.cognitive_context.findings() if report.cognitive_context else [])
    ):
        if (
            finding.evidence_id not in sources
            or finding.excerpt not in sources[finding.evidence_id]
        ):
            raise ValueError("ungrounded evidence reference")


def canonicalize_quote_case(report: Intelligence, evidence: list[Evidence]) -> int:
    """Recover the exact source span for a unique case-only match; no semantic/fuzzy repair."""
    sources = {item.evidence_id: item.content for item in evidence}
    coverage = [item for group in (report.context_coverage or {}).values() for item in group]
    changed = 0
    for finding in (
        report.observed_facts
        + report.risk_signals
        + report.manipulation_hypotheses
        + coverage
        + (report.cognitive_context.findings() if report.cognitive_context else [])
    ):
        source = sources.get(finding.evidence_id)
        if source is None or finding.excerpt in source:
            continue
        matches = list(re.finditer(re.escape(finding.excerpt), source, flags=re.I))
        if len(matches) == 1:
            finding.excerpt = matches[0].group()
            changed += 1
    return changed


class Engine:
    def __init__(self, store: Store, provider: LLMProvider, settings: Settings):
        self.store, self.provider, self.settings = store, provider, settings
        self.system_prompts: dict[tuple[str, str, type[BaseModel]], str] = {}

    def system_prompt(self, name: str, language: str, schema: type[BaseModel]) -> str:
        key = (name, language, schema)
        if key not in self.system_prompts:
            prompt = (PROMPTS / (name + ".md")).read_text(encoding="utf-8")
            prompt += (
                f"\nUse {'English' if language == 'en' else 'Vietnamese'} for user-facing "
                "narrative and generated text. Keep evidence excerpts verbatim and "
                "machine-readable keys and codes unchanged."
            )
            knowledge = json.loads(
                (PROMPTS.parent / "knowledge/research.json").read_text(encoding="utf-8")
            )
            guidance = [
                item["text"]
                for item in knowledge["guidance"]
                if item["task"] == name or name == "joint"
            ]
            library = json.loads(
                (PROMPTS.parent / "knowledge/interventions.json").read_text(encoding="utf-8")
            )
            if name in {"joint", "conversational"}:
                guidance.extend(library["strategies"].values())
            self.system_prompts[key] = (
                prompt
                + "\nResearch-informed guidance:\n"
                + "\n".join(guidance)
                + "\nReturn json matching schema:\n"
                + schema_text(schema)
            )
            if name == "joint":
                self.system_prompts[key] += (
                    "\nMessage format is required: short opening sentence, "
                    'then "\\n\\n- first step\\n- second step" inside the JSON message string. '
                    "A short clarification question is the only exception. "
                    "Provide 2-3 context-specific suggested_questions. "
                    "Never tell the user to execute a payment."
                )
        return self.system_prompts[key]

    async def turn(
        self,
        state: State,
        turn: TurnInput,
        on_result: Callable[[dict[str, Any]], None] | None = None,
        on_text: Callable[[str], None] | None = None,
    ) -> dict[str, Any]:
        started = time.monotonic()
        language = turn.language or "vi"
        has_new_information = turn_has_information(state, turn)
        fingerprint = request_fingerprint(turn)
        prepared = state.model_copy(deep=True)
        prepared.revision += 1
        prepared.processing = True
        sources: list[tuple[str, Literal["user_reported", "external_conversation"]]] = [
            (turn.text, "user_reported"),
            (turn.external_conversation, "external_conversation"),
        ]
        for content, source_type in sources:
            if content.strip():
                prepared.evidence.append(
                    Evidence(
                        source_type=source_type,
                        source_reference=turn.request_id,
                        content=redact(content),
                    )
                )
        prepared.messages.append({"role": "user", "content": redact(turn.text)})
        stop = (
            turn.end_session
            or turn.decline
            or sum(message["role"] == "user" for message in prepared.messages)
            >= self.settings.session_max_turns
        )
        cached = await asyncio.to_thread(
            self.store.claim,
            state,
            turn.request_id,
            fingerprint,
            turn.revision,
            has_new_information,
            prepared,
        )
        if cached is not None:
            if on_result is not None:
                on_result(cached)
            return cached
        # Adopt the committed input snapshot without changing the object held by the registry.
        for name, value in prepared:
            setattr(state, name, value)
        turn_calls.set(0)
        state.timeline.append(
            {
                "task": "input_checkpoint",
                "status": "completed",
                "latency_seconds": round(time.monotonic() - started, 3),
            }
        )
        try:
            async with asyncio.timeout(self.settings.turn_timeout_seconds):
                if stop:
                    report = state.intelligence or Intelligence(
                        crime_script_status="insufficient_context",
                        progression_status="insufficient_context",
                    )
                    state.decision = decide(state, report, True)
                    defense = Defense(
                        message=(
                            "This chat has ended. Before sending money, verify the request "
                            "using an official channel you find independently."
                            if language == "en"
                            else "Phiên đã kết thúc. Hãy xác minh yêu cầu qua kênh chính thức"
                            " do bạn tự tìm trước khi chuyển tiền."
                        )
                    )
                else:
                    if self.settings.orchestration_mode == "joint":
                        combined = await self.call(
                            state,
                            "joint",
                            JointTurn,
                            self.settings.llm_joint_max_output_tokens,
                            language,
                            on_text,
                        )
                        report = combined.intelligence
                        defense = Defense.model_validate(
                            combined.model_dump(exclude={"intelligence"})
                        )
                    else:
                        report = await self.call(
                            state,
                            "intelligence",
                            Intelligence,
                            self.settings.llm_intelligence_max_output_tokens,
                            language,
                        )
                    corrections = canonicalize_quote_case(report, state.evidence)
                    if corrections:
                        state.timeline.append(
                            {
                                "task": "source_span_adapter",
                                "status": "completed",
                                "corrected_case_spans": corrections,
                            }
                        )
                    sources_by_id = {item.evidence_id: item.content for item in state.evidence}
                    hypotheses = report.manipulation_hypotheses
                    valid_hypotheses = [
                        finding
                        for finding in hypotheses
                        if finding.evidence_id in sources_by_id
                        and finding.excerpt in sources_by_id[finding.evidence_id]
                    ]
                    if len(valid_hypotheses) != len(hypotheses):
                        state.timeline.append(
                            {
                                "task": "optional_grounding",
                                "status": "quarantined",
                                "count": len(hypotheses) - len(valid_hypotheses),
                            }
                        )
                        report.manipulation_hypotheses = valid_hypotheses
                    # Core facts, risk signals and coverage must still be exact. Optional
                    # interpretation text is quarantined, never rewritten into a fake quote.
                    grounded(report, state.evidence)
                    if report.context_coverage is not None:
                        report.purpose_known = bool(report.context_coverage.get("purpose"))
                        coverage_keys: tuple[
                            Literal["purpose", "request", "requester", "circumstances"], ...
                        ] = ("purpose", "request", "requester", "circumstances")
                        report.sufficient_context = all(
                            report.context_coverage.get(key) for key in coverage_keys
                        )
                    state.intelligence = report
                    state.context_level = "PARTIAL_CONTEXT" if state.evidence else "LIMITED_CONTEXT"
                    if not report.purpose_known and not any(
                        e.source_type == "external_conversation" for e in state.evidence
                    ):
                        state.context_level = "LIMITED_CONTEXT"
                    if report.sufficient_context and report.purpose_known:
                        state.context_level = "FULL_CONTEXT"
                    state.decision = decide(state, report)
                    if self.settings.orchestration_mode == "sequential":
                        defense = await self.call(
                            state,
                            "conversational",
                            Defense,
                            self.settings.llm_conversational_max_output_tokens,
                            language,
                            on_text,
                        )
                    if any(
                        ref not in {e.evidence_id for e in state.evidence}
                        for ref in defense.referenced_evidence_ids
                    ):
                        raise ValueError("invalid defense reference")
                    parts = [
                        ("message", defense.message),
                        ("optional_evidence_reason", defense.optional_evidence_reason),
                    ]
                    for name in ("quick_replies", "suggested_questions", "verification_checklist"):
                        parts.extend(
                            (f"{name}.{i}", value) for i, value in enumerate(getattr(defense, name))
                        )
                    for field, value in parts:
                        try:
                            validate_defense(value)
                        except ValueError as exc:
                            state.timeline.append(
                                {
                                    "task": "safety_filter",
                                    "status": "failed",
                                    "field": field,
                                    "error_code": str(exc),
                                }
                            )
                            raise
                reconciled = reconcile(state, defense, report, language, stop)
                validate_defense(defense.message)
                if defense.question_key and defense.question_key in state.questions_asked:
                    raise ValueError("repeated question")
                if defense.question_key:
                    state.questions_asked.append(defense.question_key)
                state.response = defense
                state.status = "completed" if stop else "active"
                state.messages.append(
                    {
                        "role": "assistant",
                        "content": defense.message,
                        "source": "decision_policy" if stop or reconciled else "llm",
                    }
                )
                result: dict[str, Any] = {"state": state.model_dump(mode="json")}
        except (
            ProviderUnavailable,
            ValidationError,
            ValueError,
            QuotaExceeded,
            TimeoutError,
        ) as exc:
            state.response = None
            state.timeline.append(
                {
                    "task": "turn",
                    "status": "failed",
                    "error_type": type(exc).__name__,
                    "error_code": str(exc)
                    if type(exc) is ValueError
                    and str(exc)
                    in {
                        "sensitive information request",
                        "invalid defense reference",
                        "repeated question",
                        "ungrounded evidence reference",
                        "untrusted contact or secret in response",
                    }
                    else exc.code
                    if isinstance(exc, ProviderUnavailable)
                    else "quota_exceeded"
                    if isinstance(exc, QuotaExceeded)
                    else "provider_timeout"
                    if isinstance(exc, TimeoutError)
                    else "schema_validation"
                    if isinstance(exc, ValidationError)
                    else "output_or_provider_failure",
                }
            )
            result = {
                "state": state.model_dump(mode="json"),
                "error": "ai_unavailable",
                "error_code": state.timeline[-1]["error_code"],
                "message": (
                    "Analysis is incomplete. Your information was saved. You can try a new turn."
                    if language == "en"
                    else "Phân tích chưa hoàn tất. Thông tin đã được lưu. Bạn có thể"
                    " thử lại bằng lượt mới."
                ),
            }
            if isinstance(exc, ValidationError):
                state.timeline[-1]["validation_fields"] = ", ".join(
                    redact(".".join(map(str, item["loc"])))[:200] + ":" + item["type"]
                    for item in exc.errors(include_input=False, include_context=False)[:8]
                )
        state.processing = False
        state.operational_metrics = {
            "question_count": len(state.questions_asked),
            "last_turn_provider_attempts": turn_calls.get(),
            "logical_model_calls": sum(
                item.get("task") in {"joint", "intelligence", "conversational"}
                for item in state.timeline
            ),
            "last_strategy": state.decision.intervention_strategy
            if state.decision
            else "abstention",
            "last_turn_seconds": round(time.monotonic() - started, 3),
        }
        state.timeline.append(
            {
                "task": "turn",
                "status": "completed" if "error" not in result else "failed",
                "latency_seconds": round(time.monotonic() - started, 3),
                "revision": state.revision,
            }
        )
        result["state"] = state.model_dump(mode="json")
        if on_result is not None:
            on_result(result)
        await asyncio.to_thread(self.store.save, state, turn.request_id, result)
        return result

    async def call(
        self,
        state: State,
        name: str,
        schema: type[OutputT],
        max_tokens: int,
        language: Literal["vi", "en"],
        on_text: Callable[[str], None] | None = None,
    ) -> OutputT:
        prompt = self.system_prompt(name, language, schema)
        data: dict[str, Any] = {
            "transaction": state.input.transaction.model_dump(mode="json"),
            "evidence": [
                item.model_dump(mode="json", include={"evidence_id", "source_type", "content"})
                for item in state.evidence
            ],
            "questions_asked": state.questions_asked,
            "context_level": state.context_level,
            "recent_messages": [m for m in state.messages if m["role"] == "assistant"][-3:],
        }
        if name == "joint" and state.intelligence is not None:
            data["previous_assessment"] = state.intelligence.model_dump(
                mode="json", exclude_defaults=True
            )
        if state.input.partner_context:
            data["partner_context"] = state.input.partner_context.model_dump(mode="json")
        if name == "conversational":
            data["intelligence"] = (
                state.intelligence.model_dump(mode="json", exclude_defaults=True)
                if state.intelligence
                else None
            )
            data["decision"] = state.decision.model_dump(mode="json") if state.decision else None
        request = ModelRequest(
            request_id=state.session_id + ":" + identifier(),
            messages=(
                ConversationMessage(
                    message_id=identifier(),
                    role="system",
                    content=prompt,
                ),
                ConversationMessage(
                    message_id=identifier(),
                    role="user",
                    content=json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                ),
            ),
            configuration=ModelConfiguration(
                provider_id="deepseek",
                model_id=self.settings.deepseek_model,
                max_output_tokens=max_tokens,
            ),
        )
        started = time.monotonic()
        first_text: float | None = None
        provider_metrics.set({})
        streaming = getattr(self.provider, "generate_structured_stream", None)
        if name in {"conversational", "joint"} and on_text is not None and callable(streaming):
            last_draft = ""

            def publish(text: str) -> None:
                nonlocal last_draft, first_text
                draft = safe_draft(text)
                if CONTRADICTION.search(draft):
                    return  # Await a reconciled final response, never stream a payment guarantee.
                if draft:
                    partner = state.input.partner_context
                    if partner and partner.payment_status == "blocked":
                        draft = (
                            "The partner block remains in place. ScamMind cannot unblock it. "
                            if language == "en"
                            else "Đối tác vẫn chặn giao dịch. ScamMind không thể mở chặn. "
                        ) + draft
                    elif state.input.transaction.mandatory_warning or (
                        state.decision and state.decision.risk_level == "high"
                    ):
                        draft = (
                            "Pause the transfer and verify independently. "
                            if language == "en"
                            else "Hãy tạm dừng chuyển tiền và xác minh độc lập. "
                        ) + draft
                    if draft != last_draft:
                        if first_text is None:
                            first_text = round(time.monotonic() - started, 3)
                        last_draft = draft
                        on_text(draft)

            response = cast(OutputT, await streaming(request, schema, publish))
        else:
            response = await self.provider.generate_structured(request, schema)
        adjustments = getattr(self.provider, "output_adjustments", {}).pop(request.request_id, [])
        if adjustments:
            state.timeline.append(
                {
                    "task": "output_adapter",
                    "status": "completed",
                    "dropped_fields": ", ".join(adjustments),
                }
            )
        state.timeline.append(
            {
                "task": name,
                "status": "completed",
                "model": self.settings.deepseek_model,
                "latency_seconds": round(time.monotonic() - started, 3),
                **({"first_text_seconds": first_text} if first_text is not None else {}),
                **provider_metrics.get(),
            }
        )
        return response
