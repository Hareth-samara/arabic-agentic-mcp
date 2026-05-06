"""Arabic dialect detection tool."""

import importlib.util
import logging
import sys
from typing import Any

from arabic_agentic_mcp.schemas import DialectOutput
from arabic_agentic_mcp.tools import validate_input

logger = logging.getLogger(__name__)
if not logger.handlers:
    logger.addHandler(logging.StreamHandler(sys.stderr))

TOOL_NAME = "detect_dialect"
TOOL_DESCRIPTION = (
    "Detects Arabic dialect. Identifies MSA, Egyptian, Levantine "
    "(Palestinian/Syrian/Lebanese/Jordanian), Gulf, Moroccan, Iraqi, Yemeni."
)

DIALECT_HEAVY_EXTRA_ERROR = (
    "Dialect detection requires the heavy extra. Install with: pip install -e .[heavy]"
)
DIALECT_UNAVAILABLE_ERROR = "Dialect detection unavailable. Use Linux or Docker."

_dialect_identifier = None

DIALECT_MAP = {
    "CAI": ("egyptian", "المصري", "Egyptian"),
    "ALX": ("egyptian", "المصري", "Egyptian"),
    "ASW": ("egyptian", "المصري", "Egyptian"),
    "JER": ("levantine", "الشامي", "Levantine (Palestinian/Syrian/Lebanese/Jordanian)"),
    "ALE": ("levantine", "الشامي", "Levantine"),
    "DAM": ("levantine", "الشامي", "Levantine"),
    "AMM": ("levantine", "الشامي", "Levantine"),
    "BEI": ("levantine", "الشامي", "Levantine"),
    "SAL": ("levantine", "الشامي", "Levantine"),
    "RIY": ("gulf", "الخليجي", "Gulf (Saudi/Emirati/Kuwaiti)"),
    "JED": ("gulf", "الخليجي", "Gulf"),
    "DOH": ("gulf", "الخليجي", "Gulf"),
    "MUS": ("gulf", "الخليجي", "Gulf"),
    "KUW": ("gulf", "الخليجي", "Gulf"),
    "RAB": ("maghrebi", "المغربي", "Moroccan/North African"),
    "FES": ("maghrebi", "المغربي", "Moroccan/North African"),
    "TUN": ("maghrebi", "المغربي", "Moroccan/North African"),
    "ALG": ("maghrebi", "المغربي", "Moroccan/North African"),
    "TRI": ("maghrebi", "المغربي", "Moroccan/North African"),
    "SFX": ("maghrebi", "المغربي", "Moroccan/North African"),
    "BAG": ("iraqi", "العراقي", "Iraqi"),
    "BAS": ("iraqi", "العراقي", "Iraqi"),
    "MOS": ("iraqi", "العراقي", "Iraqi"),
    "SAN": ("yemeni", "اليمني", "Yemeni"),
    "MSA": ("msa", "الفصحى", "Modern Standard Arabic"),
}


def _map_label(label: str) -> tuple[str, str, str]:
    return DIALECT_MAP.get(label.upper(), ("other", "أخرى", "Other Arabic Dialect"))


def _get_identifier() -> Any:
    global _dialect_identifier
    if _dialect_identifier is None:
        if importlib.util.find_spec("camel_tools") is None:
            raise ImportError(DIALECT_HEAVY_EXTRA_ERROR)

        logger.info("Loading dialect identifier (first call)...")
        try:
            from camel_tools.dialectid import DialectIdentifier
        except ImportError as exc:
            raise RuntimeError(DIALECT_UNAVAILABLE_ERROR) from exc

        try:
            _dialect_identifier = DialectIdentifier.pretrained()
        except Exception as exc:
            raise RuntimeError(DIALECT_UNAVAILABLE_ERROR) from exc

        logger.info("Dialect identifier loaded.")
    return _dialect_identifier


def _prediction_scores(prediction: Any) -> dict[str, float]:
    scores = getattr(prediction, "scores", {})
    if isinstance(scores, dict):
        return {str(label): float(score) for label, score in scores.items()}
    return {}


def detect_dialect(text: str) -> dict:
    """Detect Arabic dialect with a lazily loaded CAMeL Tools model."""
    validation = validate_input(text)
    if not validation["valid"]:
        return {"success": False, "error": validation["error"]}

    try:
        identifier = _get_identifier()
        predictions = identifier.predict([text])
        prediction = predictions[0] if isinstance(predictions, list) else predictions
        top_label = str(getattr(prediction, "top", "other"))
        dialect, dialect_ar, dialect_en = _map_label(top_label)

        scores = _prediction_scores(prediction)
        top_3 = []
        for label, confidence in sorted(scores.items(), key=lambda item: item[1], reverse=True)[:3]:
            mapped_dialect, mapped_ar, mapped_en = _map_label(label)
            top_3.append(
                {
                    "label": label,
                    "dialect": mapped_dialect,
                    "dialect_ar": mapped_ar,
                    "dialect_en": mapped_en,
                    "confidence": confidence,
                }
            )

        confidence = float(scores.get(top_label, top_3[0]["confidence"] if top_3 else 0.0))

        return DialectOutput(
            dialect=dialect,
            dialect_ar=dialect_ar,
            dialect_en=dialect_en,
            confidence=confidence,
            top_3=top_3,
        ).model_dump()
    except ImportError:
        return {"success": False, "error": DIALECT_HEAVY_EXTRA_ERROR}
    except RuntimeError as exc:
        if str(exc) == DIALECT_UNAVAILABLE_ERROR:
            return {"success": False, "error": DIALECT_UNAVAILABLE_ERROR}
        return {"success": False, "error": str(exc)}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


detect_dialect_text = detect_dialect
