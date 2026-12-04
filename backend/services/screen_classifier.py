"""
Screen-state classifier for Clash of Clans frames.

Two-tier approach:
  1. Local heuristic (fast, no API call) — keyword/colour pattern matching on OCR text
  2. Gemini fallback (only when heuristic confidence < threshold)

Both are used only on authorized content. The classifier never receives frames from
unrelated apps, personal notifications, or background content.
"""
import logging
from typing import Optional

from ..schemas.game_state import ScreenType
from ..schemas.observation import ClassificationResult, DataProvenance

logger = logging.getLogger(__name__)

_CONFIDENCE_THRESHOLD = 0.75  # below this, try Gemini

# Keyword → (screen_type, confidence) ordered by specificity
_KEYWORD_RULES: list[tuple[list[str], ScreenType, float]] = [
    # RAID_RESULT — checked first; "attack result"/"battle over" are unique to result screen
    (["attack result", "battle over"], ScreenType.RAID_RESULT, 0.95),
    (["attack result", "victory"], ScreenType.RAID_RESULT, 0.95),
    (["attack result", "defeat"], ScreenType.RAID_RESULT, 0.95),
    (["loot earned", "battle over"], ScreenType.RAID_RESULT, 0.90),
    (["you earned", "victory", "defeat"], ScreenType.RAID_RESULT, 0.90),
    (["loot earned", "resources gained"], ScreenType.RAID_RESULT, 0.85),
    # RAID_ACTIVE — unique in-battle indicators
    (["troops remaining", "time remaining", "deploy", "next wave"], ScreenType.RAID_ACTIVE, 0.90),
    (["destruction", "stars earned"], ScreenType.RAID_ACTIVE, 0.85),
    # ENEMY_PREVIEW
    (["scout", "enemy village", "start attack", "end battle"], ScreenType.ENEMY_PREVIEW, 0.88),
    (["village info", "defense log"], ScreenType.ENEMY_PREVIEW, 0.80),
    # WAR_SCREEN
    (["clan war", "preparation day", "battle day", "war ended"], ScreenType.WAR_SCREEN, 0.90),
    (["total stars", "enemy clan", "our clan"], ScreenType.WAR_SCREEN, 0.85),
    (["war map", "attack!", "attacks remaining"], ScreenType.WAR_SCREEN, 0.80),
    # HOME_VILLAGE
    (["town hall", "builder", "gold mine", "elixir collector"], ScreenType.HOME_VILLAGE, 0.85),
    (["upgrade", "gold storage", "dark elixir"], ScreenType.HOME_VILLAGE, 0.78),
    (["shield", "resources", "collectors"], ScreenType.HOME_VILLAGE, 0.72),
]


def classify_from_ocr_text(ocr_text: str) -> ClassificationResult:
    """Heuristic classification from raw concatenated OCR text."""
    lower = ocr_text.lower()

    best_type = ScreenType.UNKNOWN
    best_confidence = 0.0
    best_indicators: list[str] = []

    for keywords, screen_type, confidence in _KEYWORD_RULES:
        matched = [kw for kw in keywords if kw in lower]
        if matched:
            # scale confidence by fraction of keywords matched
            scaled = confidence * (len(matched) / len(keywords))
            if scaled > best_confidence:
                best_confidence = scaled
                best_type = screen_type
                best_indicators = matched

    return ClassificationResult(
        screen_type=best_type,
        confidence=best_confidence,
        method=DataProvenance.HEURISTIC,
        indicators=best_indicators,
    )


async def classify_screen(
    ocr_text: str,
    frame_b64: Optional[str] = None,
    use_gemini_fallback: bool = True,
) -> ClassificationResult:
    """
    Classify the current screen state.

    Uses local heuristic first. Falls back to Gemini Vision only when:
      - heuristic confidence < _CONFIDENCE_THRESHOLD
      - frame_b64 is provided
      - use_gemini_fallback is True
      - GEMINI_API_KEY is configured

    Raw frames are sent to Gemini only for authorized game-screen content.
    """
    result = classify_from_ocr_text(ocr_text)

    if result.confidence >= _CONFIDENCE_THRESHOLD or not frame_b64 or not use_gemini_fallback:
        return result

    # Gemini fallback for ambiguous frames
    try:
        from .gemini import classify_screen_from_frame  # local import avoids circular dep at module load
        gemini_label = await classify_screen_from_frame(frame_b64)
        if gemini_label:
            mapped = _map_gemini_label(gemini_label)
            if mapped != ScreenType.UNKNOWN:
                return ClassificationResult(
                    screen_type=mapped,
                    confidence=0.82,
                    method=DataProvenance.GEMINI,
                    indicators=[f"gemini:{gemini_label}"],
                )
    except Exception as exc:
        logger.warning("Gemini classification fallback failed: %s", exc)

    return result


def _map_gemini_label(label: str) -> ScreenType:
    """Map Gemini free-text response to ScreenType."""
    lower = label.lower()
    mapping = {
        "home": ScreenType.HOME_VILLAGE,
        "home_village": ScreenType.HOME_VILLAGE,
        "war": ScreenType.WAR_SCREEN,
        "war_screen": ScreenType.WAR_SCREEN,
        "enemy": ScreenType.ENEMY_PREVIEW,
        "enemy_preview": ScreenType.ENEMY_PREVIEW,
        "scout": ScreenType.ENEMY_PREVIEW,
        "raid": ScreenType.RAID_ACTIVE,
        "raid_active": ScreenType.RAID_ACTIVE,
        "attack": ScreenType.RAID_ACTIVE,
        "result": ScreenType.RAID_RESULT,
        "raid_result": ScreenType.RAID_RESULT,
        "battle_over": ScreenType.RAID_RESULT,
    }
    for key, screen_type in mapping.items():
        if key in lower:
            return screen_type
    return ScreenType.UNKNOWN
