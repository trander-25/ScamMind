"""Only seams used by the implemented interview and batch orchestration."""

from typing import Protocol

from scammind_contracts import Conversation

from .schemas import (
    CaseIntelligence,
    ConversationTranscript,
    IntelligenceRecord,
    InterviewSession,
    ProcessingFailure,
    SafetyAssessment,
)


class GeneratorComponent(Protocol):
    async def generate(self, conversation: Conversation) -> str: ...


class SafetyComponent(Protocol):
    async def assess(self, conversation: Conversation) -> SafetyAssessment: ...


class ExtractionComponent(Protocol):
    async def extract(self, transcript: ConversationTranscript) -> CaseIntelligence: ...


class SessionRepository(Protocol):
    async def create_session(self, session: InterviewSession) -> None: ...
    async def get_session(self, session_id: str) -> InterviewSession: ...
    async def save_session(self, session: InterviewSession) -> None: ...
    async def get_transcript(self, session_id: str) -> ConversationTranscript: ...
    async def pending_transcripts(self, limit: int) -> tuple[ConversationTranscript, ...]: ...
    async def mark_processed(self, session_id: str) -> None: ...
    async def record_failure(self, failure: ProcessingFailure) -> None: ...


class IntelligenceStore(Protocol):
    async def save_intelligence(self, record: IntelligenceRecord) -> None: ...
    async def get_intelligence(self, transcript_id: str) -> IntelligenceRecord: ...
