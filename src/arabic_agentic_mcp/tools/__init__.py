"""Shared utilities for arabic-agentic-mcp tools."""

import re


def is_arabic(text: str) -> bool:
    """Check if text contains Arabic characters in Unicode range 0600-06FF."""
    return any("\u0600" <= char <= "\u06ff" for char in text)


def validate_input(text: str, max_chars: int = 10000) -> dict[str, bool | str | None]:
    """Validate shared text input constraints."""
    if text is None:
        return {"valid": False, "error": "Input text cannot be None."}
    if not isinstance(text, str):
        return {"valid": False, "error": "Input text must be a string."}
    if not text.strip():
        return {"valid": False, "error": "Input text cannot be empty."}
    if len(text) > max_chars:
        return {
            "valid": False,
            "error": f"Input text exceeds max_chars limit of {max_chars}.",
        }
    return {"valid": True, "error": None}


def chunk_text(text: str, max_tokens: int = 400) -> list[str]:
    """Split text on simple Arabic sentence boundaries."""
    if not text or not text.strip():
        return []

    if len(text) / 4 <= max_tokens:
        return [text.strip()]

    parts = re.split(r"(?:\r?\n\s*\r?\n|[.؟!،])", text)
    return [part.strip() for part in parts if part.strip()]
