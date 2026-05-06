from typing import Any

from pydantic import BaseModel


class NormalizeInput(BaseModel):
    text: str
    remove_tashkeel: bool = True
    normalize_alef: bool = True
    remove_tatweel: bool = True
    normalize_teh_marbuta: bool = False


class NormalizeOutput(BaseModel):
    original: str
    normalized: str
    changes: dict[str, Any]
    success: bool = True
    error: str | None = None


class SentimentInput(BaseModel):
    text: str


class SentimentOutput(BaseModel):
    sentiment: str
    score: float
    all_scores: dict[str, Any]
    chunks_analyzed: int
    success: bool = True
    error: str | None = None


class DialectInput(BaseModel):
    text: str


class DialectOutput(BaseModel):
    dialect: str
    dialect_ar: str
    dialect_en: str
    confidence: float
    top_3: list[dict[str, Any]]
    success: bool = True
    error: str | None = None


class KeywordsInput(BaseModel):
    text: str
    top_n: int = 10


class KeywordsOutput(BaseModel):
    keywords: list[dict[str, Any]]
    total_words: int
    unique_words: int
    success: bool = True
    error: str | None = None


class TransliterateInput(BaseModel):
    text: str
    system: str = "simple"


class TransliterateOutput(BaseModel):
    original: str
    transliterated: str
    system_used: str
    success: bool = True
    error: str | None = None


class RTLInput(BaseModel):
    text: str
    mode: str = "unicode"


class RTLOutput(BaseModel):
    text_with_markers: str
    html: str
    markdown_hint: str
    direction: str = "rtl"
    success: bool = True
    error: str | None = None


class SafetyInput(BaseModel):
    text: str


class SafetyOutput(BaseModel):
    injection_risk: bool
    risk_level: str
    matched_patterns: list[str]
    redacted_text: str
    pii_found: list[dict[str, Any]]
    success: bool = True
    error: str | None = None


class RAGInput(BaseModel):
    text: str
    chunk_size: int = 400
    overlap: int = 50


class RAGOutput(BaseModel):
    cleaned_text: str
    chunks: list[str]
    metadata: dict[str, Any]
    success: bool = True
    error: str | None = None


class ServerInfoOutput(BaseModel):
    name: str
    version: str
    tools: list[str]
    author: str
    github: str
    supported_dialects: list[str]
