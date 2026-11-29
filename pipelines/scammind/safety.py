import re


def redact(text: str) -> str:
    text = re.sub(r"(?i)\bsk-[a-z0-9_-]{12,}", "[REDACTED_KEY]", text)
    text = re.sub(
        r"(?i)(?:postgres(?:ql)?|mysql)(?:\+[a-z0-9_]+)?://\S+", "[REDACTED_DATABASE_URL]", text
    )
    text = re.sub(
        r"(?i)((?:OTP|PIN|password|mật khẩu|mã xác thực)\s*[:=]?\s*)\S+", r"\1[REDACTED]", text
    )
    text = re.sub(r"\b\d{6,}\b", "[REDACTED_NUMBER]", text)
    if "@" in text:
        text = re.sub(r"[\w.+-]{1,64}@[\w.-]{1,253}\.[a-zA-Z]{2,63}", "[REDACTED_EMAIL]", text)
    return text


def validate_defense(text: str) -> None:
    if re.search(r"https?://|www\.|\b\d{6,}\b|sk-[a-zA-Z0-9]", text):
        raise ValueError("untrusted contact or secret in response")
    pattern = (
        r"(gửi|cung cấp|chia sẻ|nhập|cho tôi|\bsend\b|\bprovide\b|\bshare\b|\benter\b)"
        r"[^.!?\n]{0,40}(OTP|mật khẩu|PIN|mã xác thực|private key|recovery phrase)"
    )
    for match in re.finditer("(?=" + pattern + ")", text, flags=re.I):
        prefix = re.split(
            r"[,.!?;\n]|\bnhưng\b|\bbut\b|\bhowever\b", text[: match.start()], flags=re.I
        )[-1]
        if re.search(
            r"(?i)(không|đừng|tránh|do not|don't|never|avoid)\b"
            r"(?:(?!\b(?:hãy|please)\b)[^.!?\n]){0,80}$",
            prefix,
        ):
            continue
        raise ValueError("sensitive information request")


def safe_draft(text: str) -> str:
    """Publish completed, checked sentences; keep the unfinished sentence buffered."""
    ends = list(re.finditer(r"[.!?](?:\s|$)|\n", text))
    if not ends:
        return ""
    candidate = text[: ends[-1].end()].strip()
    try:
        validate_defense(candidate)
    except ValueError:
        return ""
    return candidate
