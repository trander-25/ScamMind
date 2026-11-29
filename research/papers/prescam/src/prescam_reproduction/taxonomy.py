"""Explicit, auditable PsyScam-to-PreScam mapping; no silent taxonomy merge."""

from .schemas import PsychologicalTechnique as PT

PSYSCAM_MAPPING: dict[str, PT] = {
    "Authority and Impersonation": PT.AUTHORITY,
    "Phantom Riches": PT.PHANTOM_RICHES,
    "Fear and Intimidation": PT.FEAR,
    "Liking": PT.LIKING,
    "Urgency and Scarcity": PT.URGENCY,
    "Pretext and trust": PT.PRETEXT,
    "Reciprocity": PT.SOCIAL_NORMS,
    "Consistency": PT.CONSISTENCY,
    "Social Proof": PT.SOCIAL_PROOF,
}


def map_psyscam_labels(labels: list[str]) -> tuple[PT, ...]:
    # Reciprocity -> Evoking Social Norms is broader on the target side, not equivalence.
    return tuple(dict.fromkeys(PSYSCAM_MAPPING[label.strip()] for label in labels))
