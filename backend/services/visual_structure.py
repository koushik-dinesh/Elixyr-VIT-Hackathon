"""
Visual structure detection from OCR blocks and position data.

Produces VisualStructureObservation entries with normalized coordinates.
Coordinates come from OCR bounding boxes — never hardcoded.
"""
from typing import Optional
from ..schemas.game_state import NormalizedPoint, VisualRegion
from ..schemas.observation import VisualStructureObservation
from ..services.ocr_normalizer import clean_ocr_noise


def _make_point(x: float, y: float) -> NormalizedPoint:
    return NormalizedPoint(x=max(0.0, min(1.0, x)), y=max(0.0, min(1.0, y)))


def _block_to_region(block: dict) -> Optional[VisualRegion]:
    """Build a VisualRegion from an OCR block that includes bounding-box data."""
    x = block.get("x", 0.0)
    y = block.get("y", 0.0)
    w = block.get("w", 0.05)
    h = block.get("h", 0.03)
    return VisualRegion(
        top_left=_make_point(x, y),
        bottom_right=_make_point(x + w, y + h),
    )


_STRUCTURE_KEYWORDS: dict[str, list[str]] = {
    "town_hall": ["town hall", "th "],
    "gold_storage": ["gold storage"],
    "elixir_storage": ["elixir storage"],
    "dark_elixir_storage": ["dark elixir storage"],
    "clan_castle": ["clan castle"],
    "builder_hut": ["builder", "builder's hut"],
    "air_defense": ["air defense"],
    "cannon": ["cannon"],
    "archer_tower": ["archer tower"],
    "mortar": ["mortar"],
    "x_bow": ["x-bow", "xbow"],
    "eagle_artillery": ["eagle artillery"],
    "spell_factory": ["spell factory"],
    "army_camp": ["army camp"],
    "barracks": ["barracks"],
    "hero": ["barbarian king", "archer queen", "grand warden", "royal champion", "minion prince"],
}


def detect_structures_from_ocr(
    ocr_blocks: list[dict],
) -> list[VisualStructureObservation]:
    """
    Identify game structures from OCR text and their on-screen positions.

    Returns VisualStructureObservation entries with normalized coordinates
    derived from the OCR bounding boxes — no hardcoded positions.
    """
    structures: list[VisualStructureObservation] = []
    seen_ids: set[str] = set()

    for idx, block in enumerate(ocr_blocks):
        text = clean_ocr_noise(block.get("text", "")).lower()
        x = block.get("x", 0.0)
        y = block.get("y", 0.0)

        for structure_type, keywords in _STRUCTURE_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                structure_id = f"{structure_type}_{idx}"
                if structure_id in seen_ids:
                    continue
                seen_ids.add(structure_id)

                structures.append(VisualStructureObservation(
                    structure_id=structure_id,
                    structure_type=structure_type,
                    label=text[:40],
                    normalized_position=_make_point(x, y),
                    region=_block_to_region(block),
                    confidence=0.70,
                    attributes={},
                ))

    return structures
