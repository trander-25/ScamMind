"""Condition-gated descriptive hints, P1 IV.B p5; exact rules/text are EXTENSION."""

import re

from .preprocessing import observation_hash
from .schemas import AnalysisResult, DialogueRound, Level, SensemakingHint

VISIBLE: dict[int, tuple[Level, ...]] = {
    0: (),
    1: (),
    2: ("lexical", "syntactic"),
    3: ("semantic", "situation"),
    4: ("lexical", "syntactic", "semantic", "situation"),
}


def make_hint(
    analysis: AnalysisResult,
    rounds: tuple[DialogueRound, ...],
    condition: int,
) -> SensemakingHint:
    if condition not in VISIBLE:
        raise ValueError("condition must be 0..4")
    if len(rounds) != analysis.analyzed_rounds or any(
        r.conversation_id != analysis.conversation_id or r.round_index != i
        for i, r in enumerate(rounds, 1)
    ):
        raise ValueError("hint must use exactly the analyzed observation prefix")
    evidence = tuple(
        dict.fromkeys(
            mid for r in rounds for m in (r.a, r.b) for mid in (m.source_ids or (m.message_id,))
        )
    )
    if evidence != analysis.evidence_ids:
        raise ValueError("hint evidence differs from analyzed prefix")
    if observation_hash(rounds) != analysis.observation_sha256:
        raise ValueError("hint content differs from analyzed prefix")
    levels = VISIBLE[condition] if analysis.analyzed_rounds else ()
    recent = rounds[-analysis.configuration.recent_rounds :]
    recent_evidence = tuple(
        dict.fromkeys(
            mid for r in recent for m in (r.a, r.b) for mid in (m.source_ids or (m.message_id,))
        )
    )
    matches: tuple[str, ...] = ()
    if condition == 1:
        text = "\n".join(m.text.lower() for r in recent for m in (r.a, r.b))
        matches = tuple(
            k
            for k in analysis.configuration.keywords
            if k and re.search(r"(?<!\w)" + re.escape(k.lower()) + r"(?!\w)", text)
        )
    patterns = analysis.patterns if condition == 4 else ()
    if condition == 0:
        message = ""
    elif not analysis.analyzed_rounds:
        message = "Không đủ hội thoại để tính alignment."
    elif condition == 1:
        message = (
            "Có keyword trong cửa sổ hiện tại." if matches else "Không có keyword đã cấu hình."
        )
    elif patterns:
        message = (
            "Phối hợp bề mặt ổn định/tăng trong khi phối hợp ý nghĩa giảm trong cửa sổ này. "
            "Hãy kiểm tra mục tiêu của hai người; pattern này không xác nhận lừa đảo."
        )
    else:
        message = "Các điểm alignment mô tả phối hợp trong phần hội thoại đã quan sát."
    return SensemakingHint(
        condition=condition,
        displayed_levels=levels,
        recent_scores={
            t.level: t.scores[-analysis.configuration.recent_rounds :]
            for t in analysis.trajectories
            if t.level in levels
        },
        summaries=tuple(s for s in analysis.recent_summaries if s.level in levels),
        patterns=patterns,
        keyword_matches=matches,
        evidence_ids=recent_evidence if condition and (levels or matches) else (),
        text=message,
        context=analysis.context,
        limitations=analysis.limitations + analysis.missing_information,
    )
