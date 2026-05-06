"""Arabic to Latin transliteration tool."""

from arabic_agentic_mcp.schemas import TransliterateOutput
from arabic_agentic_mcp.tools import validate_input

TOOL_NAME = "transliterate_arabic"
TOOL_DESCRIPTION = (
    "Converts Arabic script to Latin. Simple mode is human-readable "
    "(Hareth not Hrt). V1 supports simple system only."
)

UNSUPPORTED_SYSTEM_ERROR = "Unsupported system in v1. Only 'simple' is supported."

CHAR_MAP = {
    "ا": "a",
    "أ": "a",
    "إ": "i",
    "آ": "a",
    "ب": "b",
    "ت": "t",
    "ث": "th",
    "ج": "j",
    "ح": "h",
    "خ": "kh",
    "د": "d",
    "ذ": "dh",
    "ر": "r",
    "ز": "z",
    "س": "s",
    "ش": "sh",
    "ص": "s",
    "ض": "d",
    "ط": "t",
    "ظ": "z",
    "ع": "'",
    "غ": "gh",
    "ف": "f",
    "ق": "q",
    "ك": "k",
    "ل": "l",
    "م": "m",
    "ن": "n",
    "ه": "h",
    "و": "w",
    "ي": "y",
    "ة": "a",
    "ء": "'",
    "ى": "a",
}


def transliterate_arabic(text: str, system: str = "simple") -> dict:
    """Transliterate Arabic script to simple Latin text."""
    if system != "simple":
        return {"success": False, "error": UNSUPPORTED_SYSTEM_ERROR}

    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        transliterated: list[str] = []
        index = 0
        while index < len(text):
            if text[index : index + 2] == "لا":
                transliterated.append("la")
                index += 2
                continue
            transliterated.append(CHAR_MAP.get(text[index], text[index]))
            index += 1

        return TransliterateOutput(
            original=text,
            transliterated="".join(transliterated),
            system_used=system,
        ).model_dump()
    except Exception as exc:
        return {"success": False, "error": str(exc)}
