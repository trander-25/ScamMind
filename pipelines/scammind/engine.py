import asyncio
import hashlib
import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal, TypeVar, cast

from pydantic import BaseModel, ValidationError
from scammind_contracts import ConversationMessage, ModelConfiguration, ModelRequest
from scammind_llm_providers.protocol import LLMProvider

from .config import Settings
from .gateway import ProviderUnavailable, turn_calls
from .policy import decide
from .safety import redact, safe_draft, validate_defense
from .schemas import Defense, Evidence, Intelligence, JointTurn, State, TurnInput, identifier
from .storage import QuotaExceeded, Store

OutputT = TypeVar("OutputT", bound=BaseModel)

PROMPTS = Path(__file__).parent / "prompts"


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
        report.observed_facts + report.risk_signals + report.manipulation_hypotheses + coverage
    ):
        if (
            finding.evidence_id not in sources
            or finding.excerpt not in sources[finding.evidence_id]
        ):
            raise ValueError("ungrounded evidence reference")


class Engine:
    def __init__(self, store: Store, provider: LLMProvider, settings: Settings):
        self.store, self.provider, self.settings = store, provider, settings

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
        cached = await asyncio.to_thread(
            self.store.claim,
            state,
            turn.request_id,
            fingerprint,
            turn.revision,
            has_new_information,
        )
        if cached is not None:
            if on_result is not None:
                on_result(cached)
            return cached
        state.revision += 1
        state.processing = True
        turn_calls.set(0)
        sources: list[tuple[str, Literal["user_reported", "external_conversation"]]] = [
            (turn.text, "user_reported"),
            (turn.external_conversation, "external_conversation"),
        ]
        for content, source_type in sources:
            if content.strip():
                state.evidence.append(
                    Evidence(
                        source_type=source_type,
                        source_reference=turn.request_id,
                        content=redact(content),
                    )
                )
        state.messages.append({"role": "user", "content": redact(turn.text)})
        stop = (
            turn.end_session
            or turn.decline
            or sum(message["role"] == "user" for message in state.messages)
            >= self.settings.session_max_turns
        )
        await asyncio.to_thread(self.store.checkpoint, state, turn.request_id)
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
                    if defense.question_key and defense.question_key in state.questions_asked:
                        raise ValueError("repeated question")
                    validate_defense(
                        " ".join(
                            [
                                defense.message,
                                *defense.quick_replies,
                                *defense.verification_checklist,
                                defense.optional_evidence_reason,
                            ]
                        )
                    )
                if state.decision and state.decision.risk_level == "high":
                    keyword, prefix = (
                        ("pause the transfer", "Pause the transfer and verify independently. ")
                        if language == "en"
                        else ("tạm dừng", "Hãy tạm dừng chuyển tiền và xác minh độc lập. ")
                    )
                    if keyword not in defense.message.lower():
                        defense.message = prefix + defense.message
                if defense.question_key:
                    state.questions_asked.append(defense.question_key)
                state.response = defense
                state.status = (
                    "completed"
                    if stop or (state.decision and state.decision.terminal)
                    else "active"
                )
                state.messages.append(
                    {
                        "role": "assistant",
                        "content": defense.message,
                        "source": "decision_policy" if stop else "llm",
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
        prompt = (PROMPTS / (name + ".md")).read_text(encoding="utf-8")
        narrative_language = "English" if language == "en" else "Vietnamese"
        prompt += (
            f"\nUse {narrative_language} for user-facing narrative and generated text. "
            "Keep evidence excerpts verbatim and machine-readable keys and codes unchanged."
        )
        knowledge = json.loads(
            (PROMPTS.parent / "knowledge/research.json").read_text(encoding="utf-8")
        )
        selected = [item["text"] for item in knowledge["guidance"] if item["task"] == name]
        prompt += "\nResearch-informed guidance:\n" + "\n".join(selected)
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
                    content=prompt
                    + "\nReturn json matching schema:\n"
                    + json.dumps(schema.model_json_schema(), separators=(",", ":")),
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
        streaming = getattr(self.provider, "generate_structured_stream", None)
        if name in {"conversational", "joint"} and on_text is not None and callable(streaming):
            last_draft = ""

            def publish(text: str) -> None:
                nonlocal last_draft, first_text
                draft = safe_draft(text)
                if draft:
                    if state.input.transaction.mandatory_warning or (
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
            }
        )
        return response
