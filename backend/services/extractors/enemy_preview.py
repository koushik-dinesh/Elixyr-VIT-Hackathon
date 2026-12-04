"""Extractor for ENEMY_PREVIEW state (scouting an enemy base before attack)."""
import re
from .base import BaseExtractor, ExtractionResult
from ..ocr_normalizer import normalize_resource, normalize_th_level, clean_ocr_noise


class EnemyPreviewExtractor(BaseExtractor):

    def extract(self, ocr_blocks: list[dict], frame_width: int = 1920, frame_height: int = 1080) -> ExtractionResult:
        errors: list[str] = []
        values: dict = {}
        missing: list[str] = []
        all_text = self._all_text(ocr_blocks)

        # Enemy TH level
        th = self._safe(normalize_th_level, all_text, label="enemy_th", errors=errors)
        if th:
            values["enemy_th_level"] = th
        else:
            missing.append("enemy_th_level")

        # Available loot
        gold = self._extract_loot_value(ocr_blocks, ["gold", "available gold"], errors)
        elixir = self._extract_loot_value(ocr_blocks, ["elixir", "available elixir"], errors)
        dark = self._extract_loot_value(ocr_blocks, ["dark elixir"], errors)

        if gold is not None:
            values["available_gold"] = gold
        else:
            missing.append("available_gold")

        if elixir is not None:
            values["available_elixir"] = elixir
        else:
            missing.append("available_elixir")

        if dark is not None:
            values["available_dark_elixir"] = dark

        # Trophy value
        trophy_m = re.search(r"(\d+)\s*trophy", all_text, re.IGNORECASE)
        if trophy_m:
            values["trophy_value"] = int(trophy_m.group(1))

        # Enemy clan tag/name hint
        for block in ocr_blocks:
            text = clean_ocr_noise(block.get("text", ""))
            if re.match(r"#[A-Z0-9]{5,10}", text):
                values["enemy_tag_hint"] = text
                break

        confidence = 0.4
        if "enemy_th_level" in values:
            confidence += 0.3
        if "available_gold" in values or "available_elixir" in values:
            confidence += 0.3

        return ExtractionResult(
            extracted_values=values,
            missing_fields=missing,
            processing_errors=errors,
            confidence=min(confidence, 1.0),
            sub_state=None,
        )

    def _extract_loot_value(self, blocks: list[dict], labels: list[str], errors: list) -> int | None:
        for i, block in enumerate(blocks):
            text_lower = clean_ocr_noise(block.get("text", "")).lower()
            if any(lbl in text_lower for lbl in labels):
                # Scan only forward to avoid picking up values from an adjacent different resource
                for j in range(i, min(len(blocks), i + 4)):
                    candidate = clean_ocr_noise(blocks[j].get("text", ""))
                    # Skip percentage blocks
                    if "%" in candidate:
                        continue
                    value = self._safe(normalize_resource, candidate, label="loot", errors=errors)
                    if value is not None and value > 100:
                        return value
        return None
