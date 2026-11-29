"""Conservative local redaction; regex output still requires human privacy review."""

import hashlib
import re

from .schemas import DataProvenance, ScamReport

PATTERNS: tuple[tuple[str, str], ...] = (
    ("EMAIL", r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"),
    ("URL", r"https?://\S+|www\.\S+"),
    ("PHONE", r"(?<!\w)(?:\+?\d[\d ()-]{7,}\d)(?!\w)"),
    ("ACCOUNT", r"(?i)\b(?:account|iban|stk|tài khoản)\s*[:#]?\s*[A-Z0-9 -]{6,}\b"),
    ("POSTAL", r"\b\d{5}(?:-\d{4})?\b"),
)


def redact_text(text: str) -> tuple[str, tuple[str, ...]]:
    changes: list[str] = []
    for name, expression in PATTERNS:
        text, count = re.subn(expression, f"[{name}]", text)
        if count:
            changes.append(f"{name}:{count}")
    return text, tuple(changes)


def sanitize_report(report: ScamReport) -> ScamReport:
    text, changes = redact_text(report.narrative)
    provenance = report.provenance.model_copy(
        update={
            "privacy_status": "automatically_redacted",
            "privacy_review_id": None,
            "transformations": report.provenance.transformations + changes,
        }
    )
    return ScamReport(
        report_id=hashlib.sha256(report.report_id.encode()).hexdigest(),
        narrative=text,
        category=report.category,
        provenance=provenance,
    )


def require_processing_permission(report: ScamReport) -> None:
    require_provenance_permission(report.provenance)


def require_provenance_permission(p: DataProvenance) -> None:
    if not p.usage_authorized or p.privacy_status not in {
        "synthetic_sanitized",
        "reviewed_redacted",
    }:
        raise ValueError(
            "authorized use and explicit privacy review are required before processing"
        )
