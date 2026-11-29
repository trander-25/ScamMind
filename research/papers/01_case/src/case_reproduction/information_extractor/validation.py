"""Optional project word cap; the paper does not disclose its word limit."""

from ..schemas import CaseIntelligence


def validate_extraction(
    intelligence: CaseIntelligence, *, max_summary_words: int | None
) -> CaseIntelligence:
    if max_summary_words is not None:
        if max_summary_words <= 0:
            raise ValueError("max_summary_words must be positive when specified")
        if len(intelligence.conversation_summary.split()) > max_summary_words:
            raise ValueError("conversation_summary exceeds the project-configured word limit")
    return intelligence
