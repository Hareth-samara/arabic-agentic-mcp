"""RTL text formatting tool."""

import html

from arabic_agentic_mcp.schemas import RTLOutput
from arabic_agentic_mcp.tools import validate_input

TOOL_NAME = "format_rtl"
TOOL_DESCRIPTION = (
    "Formats Arabic text with RTL markers for correct display. "
    "Returns Unicode RTL-marked text, HTML with dir=rtl, and markdown hint. "
    "Important: display direction is controlled by the client, not this server. "
    "Use when client supports Unicode directional markers."
)

RTL_MARK = "\u200f"


def format_rtl(text: str, mode: str = "unicode") -> dict:
    """Format text with RTL display helpers."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        escaped_text = html.escape(text)
        return RTLOutput(
            text_with_markers=f"{RTL_MARK}{text}{RTL_MARK}",
            html=f"<div dir='rtl' lang='ar'>{escaped_text}</div>",
            markdown_hint=f"<div dir='rtl'>\n\n{escaped_text}\n\n</div>",
            direction="rtl",
        ).model_dump()
    except Exception as exc:
        return {"success": False, "error": str(exc)}
