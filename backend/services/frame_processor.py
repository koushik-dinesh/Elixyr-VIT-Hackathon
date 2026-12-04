"""
Frame processing pipeline — pure Python, no Android dependency.

Responsibilities:
  1. Accept raw OCR text blocks (produced by Android ML Kit on the device)
  2. Classify the screen state (heuristic + optional Gemini)
  3. Run the matching screen-specific extractor
  4. Detect visual structures from OCR bounding boxes
  5. Return a structured GameObservation

Privacy: this module never retains raw frames unnecessarily. Base64 frame
data is processed and discarded within the pipeline call.
"""
import hashlib
import logging
from datetime import datetime, timezone
from typing import Optional

from ..schemas.game_state import ObservedResources, ScreenType
from ..schemas.observation import (
    GameObservation, OCRBlock, DataProvenance, NormalizedPoint,
)
from .screen_classifier import classify_screen
from .visual_structure import detect_structures_from_ocr
from .extractors import get_extractor
from .ocr_normalizer import clean_ocr_noise

logger = logging.getLogger(__name__)

# Minimum fraction of pixel change to treat a frame as meaningfully different
_CHANGE_THRESHOLD = 0.02


def _observation_id(session_id: str, frame_id: str) -> str:
    raw = f"{session_id}:{frame_id}:{datetime.now(timezone.utc).isoformat()}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def _ocr_dicts_to_models(raw_blocks: list[dict]) -> list[OCRBlock]:
    result = []
    for b in raw_blocks:
        text = clean_ocr_noise(b.get("text", ""))
        if not text:
            continue
        result.append(OCRBlock(
            text=text,
            normalized_position=NormalizedPoint(
                x=max(0.0, min(1.0, b.get("x", 0.0))),
                y=max(0.0, min(1.0, b.get("y", 0.0))),
            ),
            confidence=b.get("confidence", 0.0),
        ))
    return result


async def process_frame(
    session_id: str,
    player_tag: str,
    frame_id: str,
    ocr_blocks: list[dict],
    frame_b64: Optional[str] = None,
    frame_width: int = 1920,
    frame_height: int = 1080,
    event_id: Optional[str] = None,
    is_replay: bool = False,
    use_gemini: bool = True,
) -> GameObservation:
    """
    Process one frame through the full pipeline.

    ocr_blocks: list of dicts, each with at minimum {"text": str}.
                Optionally include "x", "y" (normalized 0-1), "w", "h", "confidence".
    frame_b64:  Optional base64-encoded JPEG/PNG. Used only as Gemini Vision fallback.
                Not retained after this call.
    """
    errors: list[str] = []
    all_ocr_text = " ".join(b.get("text", "") for b in ocr_blocks)

    # 1. Classify screen
    try:
        classification = await classify_screen(
            ocr_text=all_ocr_text,
            frame_b64=frame_b64,
            use_gemini_fallback=use_gemini and not is_replay,
        )
    except Exception as exc:
        logger.warning("Screen classification failed: %s", exc)
        from ..schemas.observation import ClassificationResult
        classification = ClassificationResult(
            screen_type=ScreenType.UNKNOWN,
            confidence=0.0,
        )
        errors.append(f"classification_failed: {exc}")

    # 2. Extract screen-specific values
    extractor = get_extractor(classification.screen_type)
    try:
        extraction = extractor.extract(ocr_blocks, frame_width, frame_height)
    except Exception as exc:
        logger.warning("Extraction failed for %s: %s", classification.screen_type, exc)
        from .extractors.base import ExtractionResult
        extraction = ExtractionResult(processing_errors=[f"extraction_failed: {exc}"])
        errors.append(f"extraction_failed: {exc}")

    errors.extend(extraction.processing_errors)

    # 3. Detect structures
    visual_structures = []
    try:
        visual_structures = detect_structures_from_ocr(ocr_blocks)
    except Exception as exc:
        errors.append(f"structure_detection_failed: {exc}")

    # 4. Build resources if present
    resources: Optional[ObservedResources] = None
    ev = extraction.extracted_values
    if any(k in ev for k in ("gold", "elixir", "dark_elixir")):
        resources = ObservedResources(
            gold=ev.get("gold"),
            elixir=ev.get("elixir"),
            dark_elixir=ev.get("dark_elixir"),
            observation_confidence=extraction.confidence,
        )

    provenance = DataProvenance.REPLAY if is_replay else classification.method

    return GameObservation(
        observation_id=_observation_id(session_id, frame_id),
        event_id=event_id,
        player_tag=player_tag,
        session_id=session_id,
        frame_id=frame_id,
        screen_state=classification.screen_type,
        contextual_sub_state=extraction.sub_state or classification.sub_state,
        timestamp=datetime.now(timezone.utc).isoformat(),
        extracted_values=ev,
        visual_structures=visual_structures,
        ocr_blocks=_ocr_dicts_to_models(ocr_blocks),
        resources=resources,
        data_provenance=provenance,
        confidence=classification.confidence * 0.5 + extraction.confidence * 0.5,
        missing_information=extraction.missing_fields,
        processing_errors=errors,
        is_replay=is_replay,
        frame_width=frame_width,
        frame_height=frame_height,
    )
