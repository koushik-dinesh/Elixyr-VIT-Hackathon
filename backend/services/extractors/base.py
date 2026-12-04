"""Base extractor interface for screen-specific field extraction."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ExtractionResult:
    extracted_values: dict = field(default_factory=dict)
    missing_fields: list[str] = field(default_factory=list)
    processing_errors: list[str] = field(default_factory=list)
    confidence: float = 0.0
    sub_state: Optional[str] = None


class BaseExtractor(ABC):
    """
    Screen-specific information extractor.

    Each concrete extractor receives OCR text blocks and optional raw
    pixel data, and returns typed game-state values. Coordinates must
    come from actual structure detection — never hardcoded.
    """

    @abstractmethod
    def extract(
        self,
        ocr_blocks: list[dict],
        frame_width: int = 1920,
        frame_height: int = 1080,
    ) -> ExtractionResult:
        """
        Extract structured values from OCR output.

        ocr_blocks: list of dicts with at least {"text": str, "x": float, "y": float}
                    where x/y are normalized [0.0, 1.0] coordinates.
        """

    def _all_text(self, ocr_blocks: list[dict]) -> str:
        return " ".join(b.get("text", "") for b in ocr_blocks).lower()

    def _safe(self, fn, *args, label: str = "", errors: list | None = None):
        try:
            return fn(*args)
        except Exception as exc:
            if errors is not None:
                errors.append(f"{label}: {exc}")
            return None
