"""Single-process, single-event-loop storage, not durable production infrastructure."""

from .schemas import (
    ConversationTranscript,
    IntelligenceRecord,
    InterviewSession,
    ProcessingFailure,
)


class InMemoryCaseStore:
    def __init__(self) -> None:
        self._sessions: dict[str, InterviewSession] = {}
        self._transcripts: dict[str, ConversationTranscript] = {}
        self._processed: set[str] = set()
        self._intelligence: dict[str, IntelligenceRecord] = {}
        self._failures: list[ProcessingFailure] = []

    @property
    def failures(self) -> tuple[ProcessingFailure, ...]:
        return tuple(self._failures)

    async def create_session(self, session: InterviewSession) -> None:
        session_id = session.conversation.conversation_id
        if session_id in self._sessions:
            raise ValueError("session_id already exists")
        self._sessions[session_id] = session

    async def get_session(self, session_id: str) -> InterviewSession:
        return self._sessions[session_id]

    async def save_session(self, session: InterviewSession) -> None:
        session_id = session.conversation.conversation_id
        old = self._sessions[session_id]
        if old.ended_at is not None:
            raise ValueError("cannot modify a closed session")
        transcript = None
        if session.ended_at is not None and session.termination_reason is not None:
            transcript = ConversationTranscript(
                conversation=session.conversation,
                started_at=session.started_at,
                ended_at=session.ended_at,
                termination_reason=session.termination_reason,
                data_origin=session.data_origin,
            )
        # No await between snapshot writes; atomic only within this event-loop implementation.
        self._sessions[session_id] = session
        if transcript is not None:
            self._transcripts[session_id] = transcript

    async def get_transcript(self, session_id: str) -> ConversationTranscript:
        return self._transcripts[session_id]

    async def pending_transcripts(self, limit: int) -> tuple[ConversationTranscript, ...]:
        if limit <= 0:
            raise ValueError("batch limit must be positive")
        return tuple(
            value for key, value in self._transcripts.items() if key not in self._processed
        )[:limit]

    async def mark_processed(self, session_id: str) -> None:
        if session_id not in self._transcripts:
            raise KeyError(session_id)
        self._processed.add(session_id)

    async def record_failure(self, failure: ProcessingFailure) -> None:
        self._failures.append(failure)

    async def save_intelligence(self, record: IntelligenceRecord) -> None:
        self._intelligence[record.transcript_id] = record

    async def get_intelligence(self, transcript_id: str) -> IntelligenceRecord:
        return self._intelligence[transcript_id]


def export_intelligence(record: IntelligenceRecord) -> str:
    """Data export boundary only; no enforcement decisions, account actions or risk model."""
    return record.model_dump_json(exclude_none=True)
