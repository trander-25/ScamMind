"""Independent batch orchestration; new discourse state for every conversation/prefix."""

from .alignment import SituationModel, cosine, lexical_alignment, syntactic_alignment
from .interfaces import DependencyParser, EmbeddingProvider, Tokenizer
from .preprocessing import build_rounds, observation_hash
from .schemas import (
    LEVELS,
    AlignmentScore,
    AlignmentTrajectory,
    AnalysisConfig,
    AnalysisResult,
    Conversation,
    DialogueRound,
    Level,
)
from .temporal import detect_patterns, summarize


def analyze(
    conversation: Conversation,
    config: AnalysisConfig,
    tokenizer: Tokenizer,
    parser: DependencyParser,
    encoder: EmbeddingProvider,
    *,
    rounds: tuple[DialogueRound, ...] | None = None,
) -> AnalysisResult:
    observed = build_rounds(conversation) if rounds is None else rounds
    if conversation.context == "NONE" and observed:
        raise ValueError("NONE cannot be analyzed with supplied rounds")
    sources = {m.message_id: m for m in conversation.messages}
    source_order = {m.message_id: i for i, m in enumerate(conversation.messages)}
    last_source_index = -1
    for i, item in enumerate(observed, 1):
        if item.conversation_id != conversation.conversation_id or item.round_index != i:
            raise ValueError("round ownership/order mismatch")
        for utterance in (item.a, item.b):
            ids = utterance.source_ids or (utterance.message_id,)
            if any(mid not in sources for mid in ids):
                raise ValueError("round references messages outside source conversation")
            if any(sources[mid].speaker != utterance.speaker for mid in ids):
                raise ValueError("round speaker differs from source")
            if utterance.text != "\n".join(sources[mid].text for mid in ids):
                raise ValueError("round text differs from original source messages")
            for mid in ids:
                if source_order[mid] <= last_source_index:
                    raise ValueError("round source messages are repeated or out of order")
                if last_source_index >= 0 and source_order[mid] != last_source_index + 1:
                    raise ValueError("round source messages are not adjacent")
                last_source_index = source_order[mid]
    state = SituationModel(conversation.conversation_id, config.alpha)
    scores: dict[Level, list[AlignmentScore]] = {level: [] for level in LEVELS}
    for item in observed:
        a, b = item.a.text, item.b.text
        ea, eb = encoder.embed(a), encoder.embed(b)
        values = (
            lexical_alignment(a, b, tokenizer, config.stopwords),
            syntactic_alignment(a, b, parser),
            cosine(ea, eb),
            state.update(conversation.conversation_id, item.round_index, ea, eb),
        )
        evidence = tuple(mid for m in (item.a, item.b) for mid in (m.source_ids or (m.message_id,)))
        for level, value in zip(LEVELS, values, strict=True):
            scores[level].append(
                AlignmentScore(
                    round_index=item.round_index,
                    value=value,
                    evidence_ids=evidence,
                    undefined_reason="empty_union_or_zero_norm" if value is None else None,
                )
            )
    trajectories = tuple(
        AlignmentTrajectory(level=level, scores=tuple(scores[level])) for level in LEVELS
    )
    summaries = tuple(s for t in trajectories if (s := summarize(t, config.recent_rounds)))
    missing = []
    if conversation.context == "NONE" or not observed:
        missing.append("No complete observed dialogue rounds; alignment unavailable.")
    if conversation.context == "PARTIAL":
        missing.append(
            "Earlier/later dialogue unavailable; EMA starts at supplied window boundary."
        )
    if len(observed) < config.recent_rounds:
        missing.append("Fewer than configured recent rounds; pattern evidence insufficient.")
    return AnalysisResult(
        conversation_id=conversation.conversation_id,
        observation_sha256=observation_hash(observed),
        context=conversation.context,
        analyzed_rounds=len(observed),
        trajectories=trajectories,
        recent_summaries=summaries,
        patterns=detect_patterns(trajectories, config),
        evidence_ids=tuple(
            dict.fromkeys(e for s in trajectories[0].scores for e in s.evidence_ids)
        ),
        missing_information=tuple(missing),
        configuration=config,
        limitations=(
            "Alignment is not calibrated fraud probability.",
            "Original encoder/parser/alpha and hint rules are undisclosed.",
            "Heuristic patterns have not been experimentally validated.",
        ),
        resource_provenance=(
            "P1 arxiv:2604.23973v1 III p2 formulas EXPLICIT",
            "Runtime linguistic/numerical/pattern choices EXTENSION",
        ),
    )
