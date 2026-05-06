"""Arabic keyword extraction tool."""

import math
import re
from collections import Counter

from pyarabic import araby

from arabic_agentic_mcp.schemas import KeywordsOutput
from arabic_agentic_mcp.tools import validate_input

TOOL_NAME = "extract_keywords"
TOOL_DESCRIPTION = (
    "Extracts important Arabic keywords using TF-IDF scoring. "
    "Removes Arabic stopwords automatically."
)

ARABIC_STOPWORDS = {
    "في", "من", "إلى", "على", "أن", "هذا", "هذه", "ذلك", "التي", "الذي",
    "وهو", "وهي", "كان", "كانت", "هو", "هي", "نحن", "أنا", "أنت", "لكن",
    "أو", "ثم", "حتى", "عند", "بعد", "قبل", "مع", "عن", "ما", "لا",
    "إن", "قد", "لم", "لن", "منذ", "بين", "خلال", "حول", "ضد", "بسبب",
    "لأن", "إذا", "كما", "أيضا", "فقط", "جدا", "كل", "بعض", "غير", "عبر",
    "تحت", "فوق", "أمام", "خلف", "يمكن", "يجب", "ينبغي", "هناك", "هنا",
    "الآن", "دائما", "أحيانا", "أبدا", "ربما", "حيث", "بينما", "رغم",
    "وفق", "وفقا", "حسب", "إلا", "سوى", "نحو", "لدى", "عليه", "عليها",
    "منه", "منها", "فيه", "فيها", "له", "لها", "به", "بها", "وقد", "وكان",
    "وكانت", "الذين", "اللذان", "اللتان", "ومن", "وفي", "وعلى", "وإلى",
    "وأن", "لكنه", "لكنها", "وهذا", "وهذه", "ذلكم", "هؤلاء", "أولئك",
    "كذلك", "لذلك", "ولذا", "ولكن", "إذ", "إذن", "كيف", "لماذا", "متى",
    "أين", "ماذا", "وماذا", "فماذا", "بل", "إما", "سواء", "الا", "اي",
    "اذا", "اذ", "لو", "وان", "اليه", "اليها", "عنه", "عنها", "ان", "الى",
    "انا", "انت", "ايضا", "ابدا", "احيانا", "امام", "الان", "لان", "الا",
    "اول", "اخر", "اخرى", "اكثر", "اقل", "اي", "ايها", "ايتها", "بلا",
    "بكل", "تلك", "تكون", "تكونت", "صار", "صارت", "ليس", "ليست", "هما",
    "هم", "هن", "نفس", "نفسه", "نفسها", "عندما", "حين", "حينا", "ضمن",
    "دون", "لولا", "لوما", "هل", "نعم", "كلا", "جميع", "معظم", "ايضا",
}

TOKEN_RE = re.compile(r"[\s،؛:؟!.\-_/\\()\[\]{}\"'«»]+")
SENTENCE_RE = re.compile(r"[.؟!]+")
NORMALIZED_STOPWORDS = {
    araby.strip_tatweel(araby.normalize_alef(araby.strip_tashkeel(word)))
    for word in ARABIC_STOPWORDS
}


def _normalize_text(text: str) -> str:
    normalized = araby.strip_tashkeel(text)
    normalized = araby.normalize_alef(normalized)
    return araby.strip_tatweel(normalized)


def _token_pairs(original_text: str) -> list[tuple[str, str]]:
    original_tokens = [token for token in TOKEN_RE.split(original_text) if token]
    pairs: list[tuple[str, str]] = []
    for original in original_tokens:
        normalized = _normalize_text(original)
        if normalized:
            pairs.append((normalized, original))
    return pairs


def extract_keywords(text: str, top_n: int = 10) -> dict:
    """Extract Arabic keywords with simple TF-IDF scoring."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        sentences = [part.strip() for part in SENTENCE_RE.split(text) if part.strip()]
        if not sentences:
            sentences = [text.strip()]

        token_pairs = _token_pairs(text)
        filtered_pairs = [
            (normalized, original)
            for normalized, original in token_pairs
            if normalized not in NORMALIZED_STOPWORDS
            and len(normalized) > 1
            and not normalized.isnumeric()
        ]

        total_words = len(token_pairs)
        counts = Counter(normalized for normalized, _ in filtered_pairs)
        total_filtered = sum(counts.values())
        original_forms: dict[str, str] = {}
        for normalized, original in filtered_pairs:
            original_forms.setdefault(normalized, original)

        sentence_terms: list[set[str]] = []
        for sentence in sentences:
            sentence_terms.append(
                {
                    normalized
                    for normalized, _ in _token_pairs(sentence)
                    if normalized not in NORMALIZED_STOPWORDS
                    and len(normalized) > 1
                    and not normalized.isnumeric()
                }
            )

        keywords: list[dict[str, object]] = []
        sentence_count = len(sentences)
        for term, count in counts.items():
            document_frequency = sum(term in terms for terms in sentence_terms)
            term_frequency = count / total_filtered if total_filtered else 0.0
            inverse_document_frequency = (
                math.log((sentence_count + 1) / (document_frequency + 1)) + 1
            )
            score = term_frequency * inverse_document_frequency
            keywords.append(
                {
                    "keyword": original_forms[term],
                    "score": score,
                    "count": count,
                }
            )

        keywords.sort(key=lambda item: (-float(item["score"]), str(item["keyword"])))

        return KeywordsOutput(
            keywords=keywords[: max(top_n, 0)],
            total_words=total_words,
            unique_words=len(counts),
        ).model_dump()
    except Exception as exc:
        return {"success": False, "error": str(exc)}
