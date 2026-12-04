"""Extractor for RAID_RESULT state (battle outcome screen)."""
import re
from .base import BaseExtractor, ExtractionResult
from ..ocr_normalizer import normalize_resource, normalize_percentage, clean_ocr_noise


class RaidResultExtractor(BaseExtractor):

    def extract(self, ocr_blocks: list[dict], frame_width: int = 1920, frame_height: int = 1080) -> ExtractionResult:
        errors: list[str] = []
        values: dict = {}
        missing: list[str] = []
        all_text = self._all_text(ocr_blocks)

        # Stars
        star_m = re.search(r"(\d)\s*(?:star|★)", all_text, re.IGNORECASE)
        if star_m:
            values["stars"] = int(star_m.group(1))
        else:
            # Try counting ★ symbols
            stars_count = all_text.count("★")
            if stars_count > 0:
                values["stars"] = min(stars_count, 3)
            else:
                missing.append("stars")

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

        # Loot earned
        gold_earned = self._find_resource_near(ocr_blocks, ["gold", "earned"], errors)
        elixir_earned = self._find_resource_near(ocr_blocks, ["elixir", "earned"], errors)
        dark_earned = self._find_resource_near(ocr_blocks, ["dark elixir"], errors)

        if gold_earned is not None:
            values["gold_earned"] = gold_earned
        if elixir_earned is not None:
            values["elixir_earned"] = elixir_earned
        if dark_earned is not None:
            values["dark_elixir_earned"] = dark_earned

        # Victory / defeat
        if "victory" in all_text or "attack success" in all_text:
            values["outcome"] = "victory"
        elif "defeat" in all_text or "attack failed" in all_text:
            values["outcome"] = "defeat"
        else:
            missing.append("outcome")

        confidence = 0.3
        if "stars" in values:
            confidence += 0.4
        if "destruction_percent" in values:
            confidence += 0.3

        return ExtractionResult(
            extracted_values=values,
            missing_fields=missing,
            processing_errors=errors,
            confidence=min(confidence, 1.0),
            sub_state=None,
        )

    def _find_resource_near(self, blocks: list[dict], labels: list[str], errors: list) -> int | None:
        for i, block in enumerate(blocks):
            text_lower = clean_ocr_noise(block.get("text", "")).lower()
            if any(lbl in text_lower for lbl in labels):
                # Scan forward only; skip percentage blocks; require minimum value
                for j in range(i, min(len(blocks), i + 4)):
                    candidate = clean_ocr_noise(blocks[j].get("text", ""))
                    if "%" in candidate:
                        continue
                    value = self._safe(normalize_resource, candidate, label="loot_earned", errors=errors)
                    if value is not None and value > 100:
                        return value
        return None
