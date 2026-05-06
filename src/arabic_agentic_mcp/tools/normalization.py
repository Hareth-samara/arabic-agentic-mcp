"""Arabic text normalization tool."""

from itertools import zip_longest

from pyarabic import araby

from arabic_agentic_mcp.schemas import NormalizeOutput
from arabic_agentic_mcp.tools import validate_input

TOOL_NAME = "normalize_arabic"
TOOL_DESCRIPTION = (
    "Normalizes Arabic text before any processing. Removes tashkeel "
    "(diacritics), normalizes alef variants (أإآ→ا), removes tatweel (ـ). "
    "Always use this before sentiment or keyword extraction for better accuracy."
)


def _changed_char_count(before: str, after: str) -> int:
    return sum(left != right for left, right in zip_longest(before, after))


def normalize_arabic(
    text: str,
    remove_tashkeel: bool = True,
    normalize_alef: bool = True,
    remove_tatweel: bool = True,
    normalize_teh_marbuta: bool = False,
) -> dict:
    """Normalize Arabic text for downstream processing."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        normalized = text
        changes: dict[str, int] = {}

        if remove_tashkeel:
            before = normalized
            normalized = araby.strip_tashkeel(normalized)
            changes["remove_tashkeel"] = _changed_char_count(before, normalized)

        if normalize_alef:
            before = normalized
            normalized = araby.normalize_alef(normalized)
            changes["normalize_alef"] = _changed_char_count(before, normalized)

        if remove_tatweel:
            before = normalized
            normalized = araby.strip_tatweel(normalized)
            changes["remove_tatweel"] = _changed_char_count(before, normalized)

        if normalize_teh_marbuta:
            before = normalized
            normalized = normalized.replace("ة", "ه")
            changes["normalize_teh_marbuta"] = _changed_char_count(before, normalized)

        return NormalizeOutput(
            original=text,
            normalized=normalized,
            changes=changes,
        ).model_dump()
    except Exception as exc:
        return {"success": False, "error": str(exc)}
