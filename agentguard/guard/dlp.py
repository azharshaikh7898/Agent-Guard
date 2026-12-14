import math
import re
from collections import Counter

PATTERNS = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "private_key": re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.S),
    "secret_assignment": re.compile(
        r"(?i)\b[A-Z0-9_]*(?:KEY|SECRET|TOKEN|PASSWORD|DATABASE_URL)[A-Z0-9_]*\s*=\s*\S{6,}"),
    "url_credentials": re.compile(r"[a-z]+://[^\s:@/]+:[^\s@/]+@"),
}
HIGH_ENTROPY = re.compile(r"[A-Za-z0-9+/_\-]{32,}")


def shannon(s: str) -> float:
    n = len(s)
    return -sum(c / n * math.log2(c / n) for c in Counter(s).values())


def redact(text: str):
    """Returns (redacted_text, list_of_rule_names_that_fired)."""
    hits = []
    for name, pat in PATTERNS.items():
        text, n = pat.subn(f"[REDACTED:{name}]", text)
        if n:
            hits.append(name)

    def _ent(m):
        if shannon(m.group(0)) > 4.0:
            hits.append("high_entropy")
            return "[REDACTED:high_entropy]"
        return m.group(0)

    text = HIGH_ENTROPY.sub(_ent, text)
    return text, hits


def scan(text: str):
    return redact(text)[1]
