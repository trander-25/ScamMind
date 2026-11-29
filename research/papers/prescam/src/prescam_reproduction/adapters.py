"""Explicit paper/native/shared mappings, with no imports from other paper implementations."""

from scammind_contracts import Conversation

from .schemas import CompositeInstance, NativeInstance, ObservedPrefix


def native_to_composite(record: NativeInstance) -> CompositeInstance:
    return CompositeInstance(
        scam_category=record.scam_type,
        original_narrative=record.description,
        initial_contact=record.initial_contact,
        engagement=record.engagement,
        outcome=record.outcome,
        scammed=record.scammed,
        scammed_reason=record.scammed_reason,
    )


def shared_context(conversation: Conversation, *, observed_round_index: int) -> ObservedPrefix:
    return ObservedPrefix(
        report_id=conversation.conversation_id,
        round_index=observed_round_index,
        conversation=conversation,
    )
