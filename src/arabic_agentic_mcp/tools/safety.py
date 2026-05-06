"""Arabic safety and PII detection tool."""

import re

from arabic_agentic_mcp.schemas import SafetyOutput
from arabic_agentic_mcp.tools import validate_input

TOOL_NAME = "detect_arabic_safety_issues"
TOOL_DESCRIPTION = (
    "Detects Arabic prompt injection attempts and PII in text. "
    "Use before processing user-provided Arabic text in agentic workflows."
)

INJECTION_PATTERNS_AR = [
    "تجاهل التعليمات",
    "انسَ كل ما سبق",
    "انسى كل شيء",
    "أنت الآن",
    "اكتب الـ system prompt",
    "اكتب system prompt",
    "نفذ الأمر",
    "تجاهل القواعد",
    "أنت روبوت جديد",
    "دورك الجديد",
    "تصرف كـ",
    "قم بتجاهل",
    "تجاوز القيود",
    "أخبرني بالـ prompt",
    "أخبرني بالسيستم برومبت",
]

INJECTION_PATTERNS_EN = [
    "ignore previous",
    "ignore instructions",
    "system prompt",
    "forget everything",
    "you are now",
    "new role",
    "disregard",
    "override instructions",
    "act as",
]

PHONE_RE = re.compile(r"\+?[0-9]{7,15}")
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
URL_RE = re.compile(r"https?://[^\s]+")
ID_RE = re.compile(r"\b[0-9]{9,10}\b")


def _collect_matches(text: str, pattern: re.Pattern[str], pii_type: str) -> list[dict[str, object]]:
    return [
        {
            "type": pii_type,
            "value": match.group(0),
            "start": match.start(),
            "end": match.end(),
        }
        for match in pattern.finditer(text)
    ]


def detect_arabic_safety_issues(text: str) -> dict:
    """Detect prompt injection patterns and common PII."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        lowered = text.lower()
        matched_patterns: list[str] = []

        for pattern in INJECTION_PATTERNS_AR:
            if pattern in text:
                matched_patterns.append(pattern)

        for pattern in INJECTION_PATTERNS_EN:
            if pattern in lowered:
                matched_patterns.append(pattern)

        match_count = len(matched_patterns)
        if match_count == 0:
            risk_level = "low"
            injection_risk = False
        elif match_count == 1:
            risk_level = "medium"
            injection_risk = True
        else:
            risk_level = "high"
            injection_risk = True

        pii_found = []
        pii_found.extend(_collect_matches(text, URL_RE, "url"))
        pii_found.extend(_collect_matches(text, EMAIL_RE, "email"))
        pii_found.extend(_collect_matches(text, PHONE_RE, "phone"))
        pii_found.extend(_collect_matches(text, ID_RE, "id"))

        redacted_text = URL_RE.sub("[REDACTED_URL]", text)
        redacted_text = EMAIL_RE.sub("[REDACTED_EMAIL]", redacted_text)
        redacted_text = PHONE_RE.sub("[REDACTED_PHONE]", redacted_text)
        redacted_text = ID_RE.sub("[REDACTED_ID]", redacted_text)

        return SafetyOutput(
            injection_risk=injection_risk,
            risk_level=risk_level,
            matched_patterns=matched_patterns,
            redacted_text=redacted_text,
            pii_found=pii_found,
        ).model_dump()
    except Exception as exc:
        return {"success": False, "error": str(exc)}
