"""
Gemini Flash multimodal AI service.
API key lives server-side only — never transmitted to mobile.
When no API key is set, all calls return safe fallback values (UNKNOWN / None).
"""
import logging
import asyncio
import json
from typing import Optional
from datetime import datetime
from ..config import get_settings

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2.0

# Usage tracking (session-scoped, in-memory)
_usage = {"calls": 0, "errors": 0, "last_call": None}


def get_usage_stats() -> dict:
    return dict(_usage)


def _get_model():
    settings = get_settings()
    if not settings.gemini_api_key:
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        return genai.GenerativeModel(settings.gemini_model)
    except ImportError:
        logger.error("google-generativeai not installed — Gemini unavailable")
        return None
    except Exception as e:
        logger.error("Gemini client init error: %s", e)
        return None


async def _generate_with_retry(model, parts: list) -> Optional[str]:
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            _usage["calls"] += 1
            _usage["last_call"] = datetime.utcnow().isoformat()
            response = model.generate_content(parts)
            return response.text.strip()
        except Exception as e:
            _usage["errors"] += 1
            logger.error("Gemini generate error (attempt %d): %s", attempt, e)
            if attempt < MAX_RETRIES:
                await asyncio.sleep(RETRY_DELAY_SECONDS * attempt)
    return None


async def classify_screen_from_frame(frame_b64: str) -> str:
    model = _get_model()
    if not model:
        return "UNKNOWN"

    valid_screens = {"HOME_VILLAGE", "WAR_SCREEN", "ENEMY_PREVIEW", "RAID_ACTIVE", "RAID_RESULT", "UNKNOWN"}
    prompt = (
        "You are analyzing a Clash of Clans game screen. "
        "Classify this screen as exactly one of: "
        "HOME_VILLAGE, WAR_SCREEN, ENEMY_PREVIEW, RAID_ACTIVE, RAID_RESULT, UNKNOWN. "
        "Respond with only the classification label, nothing else."
    )
    image_part = {"mime_type": "image/jpeg", "data": frame_b64}
    result = await _generate_with_retry(model, [prompt, image_part])
    if result and result.upper() in valid_screens:
        return result.upper()
    return "UNKNOWN"


async def analyze_base_with_gemini(frame_b64: str, context: dict) -> Optional[dict]:
    model = _get_model()
    if not model:
        return None

    image_part = {"mime_type": "image/jpeg", "data": frame_b64}
    prompt = (
        "You are ELIXYR's Scout agent analyzing an enemy Clash of Clans base. "
        "Analyze the visible base layout and provide a JSON response with these keys: "
        "town_hall_position ({x: float 0-1, y: float 0-1}), "
        "defensive_structures (list of {name, position: {x, y}, threat_level: low|medium|high}), "
        "attack_recommendation (string), "
        "minimum_stars_achievable (int 0-3), "
        "confidence (float 0.0-1.0). "
        "Return ONLY valid JSON, no markdown or explanation."
    )
    result = await _generate_with_retry(model, [prompt, image_part])
    if not result:
        return None
    try:
        # Strip markdown code fences if present
        text = result.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text
            text = text.rsplit("```", 1)[0].strip()
        return json.loads(text)
    except json.JSONDecodeError as e:
        logger.error("Gemini JSON parse error: %s — raw: %s", e, result[:200])
        return None


async def generate_advice_line(context: dict) -> Optional[str]:
    model = _get_model()
    if not model:
        return None

    prompt = (
        f"You are ELIXYR, an AI gaming companion for Clash of Clans. "
        f"The current game state is: {json.dumps(context)}. "
        f"Write exactly one short, specific action sentence (under 15 words) advising the player. "
        f"No preamble, no markdown, just the sentence."
    )
    result = await _generate_with_retry(model, [prompt])
    if result:
        # Trim to first sentence
        sentence = result.split(".")[0].strip()
        return sentence[:200]
    return None
