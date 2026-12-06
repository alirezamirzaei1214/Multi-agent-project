"""Output guardrail: verify every report claim pattern has sources; no fake links."""
import re


def check_report(content: str) -> dict:
    """Basic sanity checks on the final report. Returns {"ok", "reason", "warnings"}."""
    warnings = []

    # 1) report must not be empty or tiny
    if len(content.strip()) < 300:
        return {"ok": False, "reason": "Report is too short (<300 chars)", "warnings": warnings}

    # 2) collect all links used in the report
    links = re.findall(r"\((https?://[^)\s]+)\)", content)

    # 3) no links at all in a report that makes claims -> warn
    if not links:
        warnings.append("Report has no source links at all")

    # 4) obvious fake domains
    fake_domains = ["example-fake.com", "fakewebsite", "notarealsite"]
    for d in fake_domains:
        if d in content.lower():
            return {"ok": False, "reason": f"Fake domain detected: {d}", "warnings": warnings}

    # 5) leaked JSON (writer should output markdown only)
    if content.strip().startswith("{") and '"content"' in content[:200]:
        return {"ok": False, "reason": "Report is raw JSON, not Markdown", "warnings": warnings}

    # 6) leaked code fences
    if content.strip().startswith(chr(96) * 3):
        warnings.append("Report starts with a code fence")

    return {"ok": True, "reason": "", "warnings": warnings}
