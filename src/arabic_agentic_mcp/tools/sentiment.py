"""Arabic sentiment analysis tool."""

import importlib.util
import logging
import sys
from typing import Any

from arabic_agentic_mcp.config import CHUNK_MAX_TOKENS, SENTIMENT_MODEL
from arabic_agentic_mcp.schemas import SentimentOutput
from arabic_agentic_mcp.tools import chunk_text, validate_input
from arabic_agentic_mcp.tools.normalization import normalize_arabic

logger = logging.getLogger(__name__)
if not logger.handlers:
    logger.addHandler(logging.StreamHandler(sys.stderr))

TOOL_NAME = "analyze_sentiment"
TOOL_DESCRIPTION = (
    "Analyzes Arabic text sentiment (positive/negative/neutral). "
    "Works with MSA and dialects. Auto-handles long texts by chunking."
)

SENTIMENT_HEAVY_EXTRA_ERROR = (
    "Sentiment analysis requires the heavy extra. Install with: pip install -e .[heavy]"
)

_tokenizer = None
_model = None
_torch = None


def _get_model() -> tuple[Any, Any, Any]:
    global _tokenizer, _model, _torch
    if _model is None:
        if (
            importlib.util.find_spec("torch") is None
            or importlib.util.find_spec("transformers") is None
        ):
            raise ImportError(SENTIMENT_HEAVY_EXTRA_ERROR)

        logger.info("Loading Arabic sentiment model (first call)...")
        try:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
        except ImportError as exc:
            raise ImportError(SENTIMENT_HEAVY_EXTRA_ERROR) from exc

        _tokenizer = AutoTokenizer.from_pretrained(SENTIMENT_MODEL)
        _model = AutoModelForSequenceClassification.from_pretrained(SENTIMENT_MODEL)
        _model.eval()
        _torch = torch
        logger.info("Sentiment model loaded.")
    return _tokenizer, _model, _torch


def _normalize_label(label: str, index: int) -> str:
    cleaned = label.lower().replace("label_", "").strip()
    if cleaned in {"positive", "negative", "neutral"}:
        return cleaned
    fallback = {0: "negative", 1: "neutral", 2: "positive"}
    return fallback.get(index, cleaned)


def _label_for_index(id2label: dict[Any, Any], index: int) -> str:
    label = id2label.get(index, id2label.get(str(index), f"LABEL_{index}"))
    return _normalize_label(str(label), index)


def analyze_sentiment(text: str) -> dict:
    """Analyze Arabic sentiment with a lazily loaded transformer model."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        normalized_result = normalize_arabic(text)
        if not normalized_result.get("success"):
            return {
                "success": False,
                "error": normalized_result.get("error", "Normalization failed."),
            }
        normalized_text = str(normalized_result["normalized"])
        chunks = (
            chunk_text(normalized_text, CHUNK_MAX_TOKENS)
            if len(normalized_text) / 4 > CHUNK_MAX_TOKENS
            else [normalized_text]
        )
        chunks = [chunk for chunk in chunks if chunk.strip()]

        tokenizer, model, torch = _get_model()
        id2label = dict(getattr(model.config, "id2label", {}))
        averaged_scores: dict[str, float] = {}
        total_weight = sum(len(chunk) for chunk in chunks) or 1

        for chunk in chunks:
            tokens = tokenizer(
                chunk,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            )
            with torch.no_grad():
                logits = model(**tokens).logits
            probs = torch.softmax(logits, dim=-1)[0].tolist()
            weight = len(chunk) / total_weight

            for index, probability in enumerate(probs):
                label = _label_for_index(id2label, index)
                averaged_scores[label] = averaged_scores.get(label, 0.0) + (
                    float(probability) * weight
                )

        for label in ("positive", "negative", "neutral"):
            averaged_scores.setdefault(label, 0.0)

        sentiment = max(averaged_scores.items(), key=lambda item: item[1])[0]
        score = averaged_scores[sentiment]

        return SentimentOutput(
            sentiment=sentiment,
            score=score,
            all_scores=averaged_scores,
            chunks_analyzed=len(chunks),
        ).model_dump()
    except ImportError:
        return {"success": False, "error": SENTIMENT_HEAVY_EXTRA_ERROR}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


analyze_sentiment_text = analyze_sentiment
