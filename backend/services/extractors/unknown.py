"""Extractor for UNKNOWN screen state — returns minimal data."""
from .base import BaseExtractor, ExtractionResult


class UnknownExtractor(BaseExtractor):

    def extract(self, ocr_blocks: list[dict], frame_width: int = 1920, frame_height: int = 1080) -> ExtractionResult:
        return ExtractionResult(
            extracted_values={},
            missing_fields=["screen_type"],
            processing_errors=[],
            confidence=0.0,
            sub_state=None,
        )
