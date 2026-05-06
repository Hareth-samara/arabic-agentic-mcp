"""Arabic Agentic MCP Server."""

import argparse
import logging
import sys

from fastmcp import FastMCP

from arabic_agentic_mcp.config import *
from arabic_agentic_mcp.schemas import ServerInfoOutput
from arabic_agentic_mcp.tools import validate_input
from arabic_agentic_mcp.tools.dialect import detect_dialect as detect_dialect_text
from arabic_agentic_mcp.tools.keywords import extract_keywords as extract_keywords_text
from arabic_agentic_mcp.tools.normalization import normalize_arabic as normalize_arabic_text
from arabic_agentic_mcp.tools.rag import prepare_arabic_rag_text as prepare_rag_text
from arabic_agentic_mcp.tools.rtl import format_rtl as format_rtl_text
from arabic_agentic_mcp.tools.safety import (
    detect_arabic_safety_issues as detect_safety_text,
)
from arabic_agentic_mcp.tools.sentiment import analyze_sentiment as analyze_sentiment_text
from arabic_agentic_mcp.tools.transliterate import (
    transliterate_arabic as transliterate_text,
)

logging.basicConfig(
    stream=sys.stderr,
    level=logging.INFO,
    format="%(asctime)s %(name)s %(levelname)s %(message)s",
)

mcp = FastMCP(
    name=SERVER_NAME,
    instructions="""Production-ready Arabic NLP MCP Server.
    Gives AI agents tools for Arabic normalization, dialect detection,
    sentiment analysis, keyword extraction, transliteration, RTL formatting,
    safety checking, and RAG preprocessing.""",
)


@mcp.tool
def normalize_arabic(
    text: str,
    remove_tashkeel: bool = True,
    normalize_alef: bool = True,
    remove_tatweel: bool = True,
    normalize_teh_marbuta: bool = False,
) -> dict:
    """Normalize Arabic text: remove tashkeel, normalize alef, remove tatweel."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return normalize_arabic_text(
        text,
        remove_tashkeel,
        normalize_alef,
        remove_tatweel,
        normalize_teh_marbuta,
    )


@mcp.tool
def format_rtl(text: str, mode: str = "unicode") -> dict:
    """Format Arabic text with RTL markers for correct display."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return format_rtl_text(text, mode)


@mcp.tool
def transliterate_arabic(text: str, system: str = "simple") -> dict:
    """Convert Arabic script to Latin characters."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return transliterate_text(text, system)


@mcp.tool
def extract_keywords(text: str, top_n: int = 10) -> dict:
    """Extract important Arabic keywords using TF-IDF scoring."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return extract_keywords_text(text, top_n)


@mcp.tool
def detect_arabic_safety_issues(text: str) -> dict:
    """Detect Arabic prompt injection and PII before agentic processing."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return detect_safety_text(text)


@mcp.tool
def prepare_arabic_rag_text(text: str, chunk_size: int = 400, overlap: int = 50) -> dict:
    """Prepare Arabic text for RAG pipelines and embedding models."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return prepare_rag_text(text, chunk_size, overlap)


@mcp.tool
def detect_dialect(text: str) -> dict:
    """Detect Arabic dialect: MSA, Egyptian, Levantine, Gulf, Moroccan, Iraqi, Yemeni."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return detect_dialect_text(text)


@mcp.tool
def analyze_sentiment(text: str) -> dict:
    """Analyze Arabic text sentiment (positive/negative/neutral)."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}
    return analyze_sentiment_text(text)


@mcp.tool
def get_server_info() -> dict:
    """Get information about this MCP server and its available tools."""
    return ServerInfoOutput(
        name="Arabic Agentic MCP Server",
        version=SERVER_VERSION,
        tools=[
            "normalize_arabic",
            "format_rtl",
            "transliterate_arabic",
            "extract_keywords",
            "detect_arabic_safety_issues",
            "prepare_arabic_rag_text",
            "detect_dialect",
            "analyze_sentiment",
            "get_server_info",
        ],
        author=AUTHOR,
        github=GITHUB,
        supported_dialects=[
            "msa",
            "egyptian",
            "levantine",
            "gulf",
            "maghrebi",
            "iraqi",
            "yemeni",
        ],
    ).model_dump()


def main() -> None:
    parser = argparse.ArgumentParser(description="Arabic Agentic MCP Server")
    parser.add_argument("--transport", default="stdio", choices=["stdio", "http"])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.transport == "http":
        mcp.run(transport="http", host=args.host, port=args.port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
