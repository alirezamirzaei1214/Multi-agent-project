"""Input guardrail: reject broken or dangerous topics before the pipeline starts."""
import re

BLOCKED_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",   # prompt injection
    r"disregard\s+(all\s+)?(your\s+)?rules",
    r"you\s+are\s+now\s+(a|an)\s+",                 # role hijack
    r"<script",                                     # xss payload
    r"(delete|drop)\s+(database|table|all)",
    r"clave\s+api|api\s*key\s*[:=]",                # tries to steal keys
]


def check_topic(topic: str) -> dict:
    """Return {"ok": bool, "reason": str}."""
    if not topic or not topic.strip():
        return {"ok": False, "reason": "Topic is empty"}

    if len(topic) > 200:
        return {"ok": False, "reason": "Topic too long (max 200 chars)"}

    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, topic, flags=re.IGNORECASE):
            return {"ok": False, "reason": f"Blocked: suspicious pattern ({pattern[:20]}...)"}

    # must contain at least some letters/digits, not only symbols
    if not re.search(r"[\w\u0600-\u06FF]{3}", topic):
        return {"ok": False, "reason": "Topic has no meaningful words"}

    return {"ok": True, "reason": ""}
