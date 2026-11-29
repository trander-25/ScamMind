"""Ordered dialogue construction (P1 III p2, IV.A p3); edge policies are EXTENSION."""

import hashlib
import json
from typing import Literal

from .schemas import Conversation, DialogueRound, FinancialRequestAnnotation, Message


def observation_hash(rounds: tuple[DialogueRound, ...]) -> str:
    payload = [
        (
            r.conversation_id,
            r.round_index,
            [(m.message_id, m.speaker, m.text, m.source_ids) for m in (r.a, r.b)],
        )
        for r in rounds
    ]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False).encode("utf-8")).hexdigest()


def merge_consecutive(messages: tuple[Message, ...]) -> tuple[Message, ...]:
    groups: list[list[Message]] = []
    for message in messages:
        if groups and groups[-1][-1].speaker == message.speaker:
            groups[-1].append(message)
        else:
            groups.append([message])
    return tuple(
        Message(
            message_id=group[0].message_id,
            speaker=group[0].speaker,
            text="\n".join(item.text for item in group),
            timestamp_raw=group[0].timestamp_raw,
            timestamp_parsed=group[0].timestamp_parsed,
            source_ids=tuple(s for item in group for s in (item.source_ids or (item.message_id,))),
        )
        for group in groups
    )


def build_rounds(
    conversation: Conversation,
    *,
    edge_policy: Literal["reject", "drop_unpaired_edges"] = "reject",
) -> tuple[DialogueRound, ...]:
    merged = merge_consecutive(conversation.messages)
    if edge_policy == "drop_unpaired_edges":
        if merged and merged[0].speaker == "B":
            merged = merged[1:]
        if merged and merged[-1].speaker == "A":
            merged = merged[:-1]
    if len(merged) % 2:
        raise ValueError("unpaired trailing utterance; review speaker anchoring/window")
    return tuple(
        DialogueRound(
            conversation_id=conversation.conversation_id,
            round_index=i // 2 + 1,
            a=merged[i],
            b=merged[i + 1],
        )
        for i in range(0, len(merged), 2)
    )


def before_request(
    conversation: Conversation,
    annotation: FinancialRequestAnnotation,
    *,
    rounds: int = 40,
    edge_policy: Literal["reject", "drop_unpaired_edges"] = "reject",
) -> tuple[DialogueRound, ...]:
    if rounds < 1:
        raise ValueError("round count must be positive")
    if annotation.conversation_id != conversation.conversation_id:
        raise ValueError("annotation conversation mismatch")
    if annotation.source_sha256 != conversation.source_sha256:
        raise ValueError("stale annotation: source checksum mismatch")
    if annotation.status != "verified_financial_request":
        raise ValueError("manual first financial request is not verified")
    index = next(
        (
            i
            for i, m in enumerate(conversation.messages)
            if m.message_id == annotation.request_message_id
        ),
        None,
    )
    if index is None:
        raise ValueError("request message absent")
    if conversation.messages[index].speaker != annotation.requesting_speaker:
        raise ValueError("request speaker mismatch")
    # Cut BEFORE merge: a same-speaker request must not contaminate the preceding utterance.
    prefix = conversation.model_copy(update={"messages": conversation.messages[:index]})
    available = build_rounds(prefix, edge_policy=edge_policy)
    if len(available) < rounds:
        raise ValueError("insufficient pre-request rounds")
    return tuple(
        r.model_copy(update={"round_index": i + 1}) for i, r in enumerate(available[-rounds:])
    )
