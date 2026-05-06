"""Arabic RAG preprocessing tool."""

import re

from pyarabic import araby

from arabic_agentic_mcp.schemas import RAGOutput
from arabic_agentic_mcp.tools import is_arabic, validate_input

TOOL_NAME = "prepare_arabic_rag_text"
TOOL_DESCRIPTION = (
    "Prepares Arabic text for RAG pipelines and embedding models. "
    "Cleans, normalizes, and chunks Arabic text with overlap. Use before "
    "creating embeddings from Arabic documents."
)

TASHKEEL_RE = re.compile(r"[\u064b-\u065f\u0670]")
REPEATED_PUNCT_RE = re.compile(r"([.؟!،؛:])\1{2,}")
SPLIT_RE = re.compile(r"(?:\r?\n\s*\r?\n|[.؟!])")


def _estimate_language(text: str) -> str:
    arabic_chars = sum("\u0600" <= char <= "\u06ff" for char in text)
    latin_chars = sum(("a" <= char.lower() <= "z") for char in text)
    if arabic_chars and latin_chars:
        return "mixed"
    if arabic_chars:
        return "arabic"
    return "other"


def _split_chunks(text: str, chunk_size: int, overlap: int) -> list[str]:
    parts = [part.strip() for part in SPLIT_RE.split(text) if part.strip()]
    if not parts:
        return []

    max_chars = max(chunk_size * 4, 1)
    chunks: list[str] = []
    current = ""

    for part in parts:
        candidate = f"{current} {part}".strip() if current else part
        if len(candidate) <= max_chars:
            current = candidate
            continue

        if current:
            chunks.append(current)
        current = part

    if current:
        chunks.append(current)

    if overlap <= 0 or len(chunks) <= 1:
        return chunks

    overlapped = [chunks[0]]
    for index in range(1, len(chunks)):
        prefix = chunks[index - 1][-overlap:].strip()
        chunk = f"{prefix} {chunks[index]}".strip() if prefix else chunks[index]
        overlapped.append(chunk)
    return overlapped


def prepare_arabic_rag_text(text: str, chunk_size: int = 400, overlap: int = 50) -> dict:
    """Clean and chunk Arabic text for RAG workflows."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        processing_steps: list[str] = []
        cleaned_text = text

        cleaned_text = re.sub(r"(?m)^\s*\d+\s*$", "", cleaned_text)
        processing_steps.append("removed standalone page numbers")

        cleaned_text = araby.normalize_alef(cleaned_text)
        processing_steps.append("normalized alef variants")

        cleaned_text = araby.strip_tatweel(cleaned_text)
        processing_steps.append("removed tatweel")

        cleaned_text = REPEATED_PUNCT_RE.sub(r"\1", cleaned_text)
        processing_steps.append("fixed repeated punctuation")

        cleaned_text = re.sub(r"\s+", " ", cleaned_text).strip()
        processing_steps.append("normalized whitespace and newlines")

        chunks = _split_chunks(cleaned_text, chunk_size=chunk_size, overlap=overlap)
        processing_steps.append("chunked text with overlap")

        metadata = {
            "total_chars": len(cleaned_text),
            "total_chunks": len(chunks),
            "avg_chunk_size": (
                sum(len(chunk) for chunk in chunks) / len(chunks) if chunks else 0.0
            ),
            "has_tashkeel": bool(TASHKEEL_RE.search(cleaned_text)),
            "estimated_language": _estimate_language(cleaned_text)
            if is_arabic(cleaned_text) or cleaned_text
            else "other",
            "processing_steps": processing_steps,
        }

        return RAGOutput(
            cleaned_text=cleaned_text,
            chunks=chunks,
            metadata=metadata,
        ).model_dump()
    except Exception as exc:
        return {"success": False, "error": str(exc)}
