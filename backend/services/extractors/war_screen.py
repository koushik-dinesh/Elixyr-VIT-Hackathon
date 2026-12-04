"""Extractor for WAR_SCREEN state."""
import re
from .base import BaseExtractor, ExtractionResult
from ..ocr_normalizer import normalize_timer_to_seconds, clean_ocr_noise


class WarScreenExtractor(BaseExtractor):

    def extract(self, ocr_blocks: list[dict], frame_width: int = 1920, frame_height: int = 1080) -> ExtractionResult:
        errors: list[str] = []
        values: dict = {}
        missing: list[str] = []
        all_text = self._all_text(ocr_blocks)

        # War phase
        sub_state = "unknown"
        if "preparation day" in all_text:
            sub_state = "preparation"
            values["war_phase"] = "preparation"
        elif "battle day" in all_text:
            sub_state = "battle_day"
            values["war_phase"] = "battle_day"
        elif "war ended" in all_text or "war over" in all_text:
            sub_state = "war_ended"
            values["war_phase"] = "war_ended"
        else:
            missing.append("war_phase")

        # Star counts — look for X/Y patterns near "stars"
        star_match = re.search(r"(\d+)\s*/\s*(\d+)\s*star", all_text, re.IGNORECASE)
        if star_match:
            values["our_stars"] = int(star_match.group(1))
            values["max_stars"] = int(star_match.group(2))
        else:
            missing.append("star_counts")

        # Attacks remaining — number comes AFTER "remaining"
        attack_match = re.search(r"attack[s]?\s*remaining[:\s]+(\d+)", all_text, re.IGNORECASE)
        if attack_match:
            values["attacks_remaining"] = int(attack_match.group(1))
        else:
            missing.append("attacks_remaining")

        # Time remaining
        for block in ocr_blocks:
            text = clean_ocr_noise(block.get("text", ""))
            if re.search(r"\d+[dhms]", text, re.IGNORECASE):
                seconds = self._safe(normalize_timer_to_seconds, text, label="war_timer", errors=errors)
                if seconds and seconds > 0:
                    values["time_remaining_seconds"] = seconds
                    break

        # Enemy clan name hint
        m = re.search(r"vs\.?\s+([A-Za-z0-9 _\-]{2,20})", all_text, re.IGNORECASE)
        if m:
            values["enemy_clan_hint"] = m.group(1).strip()

        confidence = 0.5 if sub_state != "unknown" else 0.2
        if "star_counts" not in missing:
            confidence += 0.2
        if "attacks_remaining" not in missing:
            confidence += 0.1

        return ExtractionResult(
            extracted_values=values,
            missing_fields=missing,
            processing_errors=errors,
            confidence=min(confidence, 1.0),
            sub_state=sub_state,
        )
