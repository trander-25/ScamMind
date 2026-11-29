"""Explicit asynchronous batch pump, decoupled from the real-time agent."""

import asyncio
from typing import Literal

from .interfaces import ExtractionComponent, IntelligenceStore, SessionRepository
from .schemas import (
    ConversationTranscript,
    IntelligenceRecord,
    ProcessingFailure,
    ProcessingOutcome,
)


class CasePipeline:
    def __init__(
        self,
        sessions: SessionRepository,
        extractor: ExtractionComponent,
        intelligence: IntelligenceStore,
        *,
        batch_size: int,
        extraction_origin: Literal["fake_scripted", "model_run"],
    ) -> None:
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")
        self._sessions = sessions
        self._extractor = extractor
        self._intelligence = intelligence
        self._batch_size = batch_size
        self._origin = extraction_origin
        self._batch_lock = asyncio.Lock()

    async def process_pending(self) -> tuple[ProcessingOutcome, ...]:
        async with self._batch_lock:
            batch = await self._sessions.pending_transcripts(self._batch_size)
            return tuple(await asyncio.gather(*(self._process(item) for item in batch)))

    async def _process(self, transcript: ConversationTranscript) -> ProcessingOutcome:
        session_id = transcript.conversation.conversation_id
        try:
            output = await self._extractor.extract(transcript)
            record = IntelligenceRecord(
                transcript_id=session_id,
                data_origin=transcript.data_origin,
                extraction_origin=self._origin,
                intelligence=output,
            )
            await self._intelligence.save_intelligence(record)
            await self._sessions.mark_processed(session_id)
        except Exception as error:
            # Isolation boundary: visible failure stays pending, never reported as success.
            await self._sessions.record_failure(
                ProcessingFailure(
                    transcript_id=session_id, stage="extraction", error_type=type(error).__name__
                )
            )
            return ProcessingOutcome(transcript_id=session_id, status="failed")
        return ProcessingOutcome(transcript_id=session_id, status="processed")
