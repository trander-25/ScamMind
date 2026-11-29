"""Strict native label-line reader and explicit shared-contract adapter (EXTENSION)."""

import hashlib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from scammind_contracts import Conversation as SharedConversation

from .schemas import Context, Conversation, Message, Speaker


def parse_timestamp(value: str, format_string: str, timezone: str | None = None) -> datetime:
    """Caller supplies export format/timezone; never infer a timezone from message order."""
    parsed = datetime.strptime(value, format_string)
    if parsed.tzinfo is None:
        if timezone is None:
            raise ValueError("naive timestamp requires an explicit source timezone")
        parsed = parsed.replace(tzinfo=ZoneInfo(timezone))
    return parsed


def read_lovefraud(
    path: Path,
    conversation_id: str,
    speaker_map: dict[str, Speaker],
    *,
    context: Context = "FULL",
    encoding: str = "utf-8-sig",
) -> Conversation:
    """Read labels on standalone lines; fail on unassigned preamble, never reorder text.

    Labels must be manually reviewed. An identical standalone label inside content is ambiguous.
    Unknown labels inside a body cannot be detected without a reviewed map/profile.
    """
    if set(speaker_map.values()) != {"A", "B"}:
        raise ValueError("explicit mapping for both speakers is required")
    raw = path.read_bytes()
    lines = raw.decode(encoding).splitlines()
    messages: list[Message] = []
    current: Speaker | None = None
    content: list[str] = []
    start = 0

    def flush() -> None:
        if current is not None:
            if not "\n".join(content).strip():
                raise ValueError("speaker block has no content; review native format")
            messages.append(
                Message(
                    message_id=f"line-{start}", speaker=current, text="\n".join(content).strip()
                )
            )

    for number, line in enumerate(lines, 1):
        if line.strip() in speaker_map:
            flush()
            current = speaker_map[line.strip()]
            content = []
            start = number
        elif current is None:
            if line.strip():
                raise ValueError("unmapped preamble/speaker; provide reviewed mapping")
        else:
            content.append(line)
    flush()
    if not messages:
        raise ValueError("no recognized native messages")
    return Conversation(
        conversation_id=conversation_id,
        messages=tuple(messages),
        source_sha256=hashlib.sha256(raw).hexdigest(),
        context=context,
    )


def from_shared(
    conversation: SharedConversation,
    role_to_speaker: dict[str, Speaker],
    *,
    context: Context = "PARTIAL",
) -> Conversation:
    messages = []
    for m in conversation.messages:
        if m.role not in role_to_speaker:
            raise ValueError("shared role has no explicit bilateral speaker mapping")
        messages.append(
            Message(
                message_id=m.message_id,
                speaker=role_to_speaker[m.role],
                text=m.content,
                timestamp_raw=m.created_at.isoformat() if m.created_at else None,
                timestamp_parsed=m.created_at,
            )
        )
    return Conversation(
        conversation_id=conversation.conversation_id, messages=tuple(messages), context=context
    )
