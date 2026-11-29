"""Real-time interview, with no extraction or enforcement in its turn path."""

import asyncio
from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from scammind_contracts import Conversation, ConversationMessage

from ..interfaces import GeneratorComponent, SafetyComponent, SessionRepository
from ..schemas import InterviewSession, ProcessingFailure, SafetyAssessment, TurnDecision
from .decision_logic import DecisionLogic


class ConversationalAgent:
    def __init__(
        self,
        generator: GeneratorComponent,
        safety_filter: SafetyComponent,
        decision_logic: DecisionLogic,
        sessions: SessionRepository,
    ) -> None:
        self._generator = generator
        self._safety = safety_filter
        self._decision = decision_logic
        self._sessions = sessions
        self._locks: dict[str, asyncio.Lock] = {}

    async def start(
        self, session_id: str, *, data_origin: Literal["synthetic_fixture", "research_input"]
    ) -> InterviewSession:
        session = InterviewSession(
            conversation=Conversation(conversation_id=session_id),
            started_at=datetime.now(UTC),
            data_origin=data_origin,
        )
        await self._sessions.create_session(session)
        return session

    async def submit(
        self, session_id: str, text: str, *, stop_requested: bool = False
    ) -> TurnDecision:
        async with self._locks.setdefault(session_id, asyncio.Lock()):
            session = await self._sessions.get_session(session_id)
            if session.ended_at is not None:
                raise ValueError("session has already ended")
            user = ConversationMessage(message_id=uuid4().hex, role="user", content=text)
            history = Conversation(
                conversation_id=session_id, messages=(*session.conversation.messages, user)
            )
            generated: str | None = None
            safety: SafetyAssessment | None = None
            if not stop_requested:
                results = await asyncio.gather(
                    self._generator.generate(history),
                    self._safety.assess(history),
                    return_exceptions=True,
                )
                for result in results:
                    if isinstance(result, BaseException):
                        if not isinstance(result, Exception):
                            raise result
                        await self._sessions.record_failure(
                            ProcessingFailure(
                                transcript_id=session_id,
                                stage="conversation",
                                error_type=type(result).__name__,
                            )
                        )
                generated = results[0] if isinstance(results[0], str) else None
                safety = results[1] if isinstance(results[1], SafetyAssessment) else None
            turns = sum(message.role == "user" for message in history.messages)
            decision = self._decision.decide(
                generated,
                safety,
                stop_requested=stop_requested,
                turn_limit_reached=turns >= self._decision.settings.max_user_turns,
            )
            assistant = ConversationMessage(
                message_id=uuid4().hex, role="assistant", content=decision.response
            )
            updated = InterviewSession(
                conversation=Conversation(
                    conversation_id=session_id, messages=(*history.messages, assistant)
                ),
                started_at=session.started_at,
                ended_at=datetime.now(UTC) if decision.ended else None,
                termination_reason=decision.termination_reason,
                data_origin=session.data_origin,
            )
            await self._sessions.save_session(updated)
            return decision
