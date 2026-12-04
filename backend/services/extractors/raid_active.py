"""Extractor for RAID_ACTIVE state (active attack in progress)."""
import re
from .base import BaseExtractor, ExtractionResult
from ..ocr_normalizer import normalize_timer_to_seconds, normalize_percentage, normalize_fraction, clean_ocr_noise


class RaidActiveExtractor(BaseExtractor):

    def extract(self, ocr_blocks: list[dict], frame_width: int = 1920, frame_height: int = 1080) -> ExtractionResult:
        errors: list[str] = []
        values: dict = {}
        missing: list[str] = []
        all_text = self._all_text(ocr_blocks)

        # Time remaining
        for block in ocr_blocks:
            text = clean_ocr_noise(block.get("text", ""))
            if re.search(r"\d+[ms]", text, re.IGNORECASE) and "remaining" in text.lower():
                seconds = self._safe(normalize_timer_to_seconds, text, label="raid_timer", errors=errors)
                if seconds and seconds > 0:
                    values["time_remaining_seconds"] = seconds
                    break

        # Fallback: bare timer without "remaining" label
        if "time_remaining_seconds" not in values:
            for block in ocr_blocks:
                text = clean_ocr_noise(block.get("text", ""))
                if re.match(r"^\d{1,2}:\d{2}$", text):
                    # mm:ss format
                    parts = text.split(":")
                    seconds = int(parts[0]) * 60 + int(parts[1])
                    if seconds > 0:
                        values["time_remaining_seconds"] = seconds
                        break

        if "time_remaining_seconds" not in values:
            missing.append("time_remaining_seconds")

        # Destruction percentage
        pct = None
        for block in ocr_blocks:
            text = clean_ocr_noise(block.get("text", ""))
            pct = self._safe(normalize_percentage, text, label="destruction", errors=errors)
            if pct is not None:
                values["destruction_percent"] = pct
                break
        if pct is None:
            missing.append("destruction_percent")

        # Stars earned so far
        star_m = re.search(r"(\d)\s*(?:star|★)", all_text, re.IGNORECASE)
        if star_m:
            values["stars_earned"] = int(star_m.group(1))

        # Troops remaining (housing space)
        troop_m = re.search(r"(\d+)\s*/\s*(\d+)\s*(?:troop|space|housing)", all_text, re.IGNORECASE)
        if troop_m:
            values["troops_used"] = int(troop_m.group(1))
            values["troops_capacity"] = int(troop_m.group(2))

        # Sub-state
        sub_state = "in_progress"
        if "spell" in all_text:
            sub_state = "spell_phase"

        confidence = 0.3
        if "time_remaining_seconds" in values:
            confidence += 0.3
        if "destruction_percent" in values:
            confidence += 0.4

        return ExtractionResult(
            extracted_values=values,
            missing_fields=missing,
            processing_errors=errors,
            confidence=min(confidence, 1.0),
            sub_state=sub_state,
        )
