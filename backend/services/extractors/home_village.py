"""Extractor for HOME_VILLAGE screen state."""
import re
from .base import BaseExtractor, ExtractionResult
from ..ocr_normalizer import (
    normalize_resource, normalize_timer_to_seconds, normalize_th_level, clean_ocr_noise,
)


class HomeVillageExtractor(BaseExtractor):

    def extract(self, ocr_blocks: list[dict], frame_width: int = 1920, frame_height: int = 1080) -> ExtractionResult:
        errors: list[str] = []
        values: dict = {}
        missing: list[str] = []

        all_text = self._all_text(ocr_blocks)

        # Town Hall level
        th = self._safe(normalize_th_level, all_text, label="th_level", errors=errors)
        if th:
            values["town_hall_level"] = th
        else:
            missing.append("town_hall_level")

        # Resources — scan each block for numeric patterns near resource labels
        gold = self._extract_resource_near_label(ocr_blocks, ["gold", "treasury"], errors)
        elixir = self._extract_resource_near_label(ocr_blocks, ["elixir"], errors)
        dark_elixir = self._extract_resource_near_label(ocr_blocks, ["dark elixir", "dark"], errors)

        if gold is not None:
            values["gold"] = gold
        else:
            missing.append("gold")

        if elixir is not None:
            values["elixir"] = elixir
        else:
            missing.append("elixir")

        if dark_elixir is not None:
            values["dark_elixir"] = dark_elixir
        else:
            missing.append("dark_elixir")

        # Builder availability
        builder_counts = self._extract_builder_counts(all_text, errors)
        if builder_counts:
            values.update(builder_counts)

        # Active upgrades with timers
        upgrade_timers = self._extract_upgrade_timers(ocr_blocks, errors)
        if upgrade_timers:
            values["active_upgrades"] = upgrade_timers

        # Determine sub-state
        sub_state = "idle"
        if upgrade_timers:
            sub_state = "builder_busy"
        elif "train" in all_text or "brewing" in all_text:
            sub_state = "troops_training"

        confidence = self._score_confidence(values, missing)

        return ExtractionResult(
            extracted_values=values,
            missing_fields=missing,
            processing_errors=errors,
            confidence=confidence,
            sub_state=sub_state,
        )

    def _extract_resource_near_label(self, blocks: list[dict], labels: list[str], errors: list) -> int | None:
        for i, block in enumerate(blocks):
            text_lower = clean_ocr_noise(block.get("text", "")).lower()
            if any(lbl in text_lower for lbl in labels):
                # Check adjacent blocks for a numeric value
                for j in range(max(0, i - 2), min(len(blocks), i + 3)):
                    candidate = clean_ocr_noise(blocks[j].get("text", ""))
                    value = self._safe(normalize_resource, candidate, label="resource", errors=errors)
                    if value is not None and value > 0:
                        return value
            # Also try parsing the label block itself
            value = self._safe(normalize_resource, text_lower, label="resource_inline", errors=errors)
            if value is not None and value > 10_000:  # floor to avoid false positives
                return value
        return None

    def _extract_builder_counts(self, all_text: str, errors: list) -> dict:
        result = {}
        m = re.search(r"(\d)\s*/\s*(\d)\s*builder", all_text)
        if m:
            result["builders_busy"] = int(m.group(1))
            result["builders_total"] = int(m.group(2))
        return result

    def _extract_upgrade_timers(self, blocks: list[dict], errors: list) -> list[dict]:
        timers = []
        for block in blocks:
            text = clean_ocr_noise(block.get("text", ""))
            # Look for timer patterns like "2h 30m", "1d 4h"
            if re.search(r"\d+[dhms]", text, re.IGNORECASE):
                seconds = self._safe(normalize_timer_to_seconds, text, label="timer", errors=errors)
                if seconds and seconds > 0:
                    timers.append({
                        "timer_text": text,
                        "seconds_remaining": seconds,
                        "position": {
                            "x": block.get("x", 0.0),
                            "y": block.get("y", 0.0),
                        },
                    })
        return timers

    def _score_confidence(self, values: dict, missing: list) -> float:
        key_fields = ["gold", "elixir", "town_hall_level"]
        found = sum(1 for f in key_fields if f in values)
        return round(found / len(key_fields), 2)
