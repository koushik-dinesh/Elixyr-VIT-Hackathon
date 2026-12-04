"""
OCR text normalization utilities — pure Python, no Android dependency.
Converts raw ML Kit text recognition output into typed game values.
"""
import re
from typing import Optional


_MULTIPLIERS = {"k": 1_000, "m": 1_000_000, "b": 1_000_000_000}

_RESOURCE_PATTERN = re.compile(
    r"([\d,]+(?:\.\d+)?)\s*([kmb])?",
    re.IGNORECASE,
)
_TIMER_PATTERN = re.compile(
    r"(?:(\d+)\s*d\s*)?(?:(\d+)\s*h\s*)?(?:(\d+)\s*m\s*)?(?:(\d+)\s*s)?",
    re.IGNORECASE,
)
_PERCENT_PATTERN = re.compile(r"(\d+(?:\.\d+)?)\s*%")
_FRACTION_PATTERN = re.compile(r"(\d+)\s*/\s*(\d+)")
_STAR_PATTERN = re.compile(r"(\d)\s*(?:star|★|⭐)")


def normalize_resource(text: str) -> Optional[int]:
    """Parse a resource value like '1.2M', '500K', '1,234,567' → int."""
    if not text:
        return None
    text = text.strip().replace(",", "")
    m = _RESOURCE_PATTERN.match(text)
    if not m:
        return None
    try:
        value = float(m.group(1))
        suffix = (m.group(2) or "").lower()
        if suffix in _MULTIPLIERS:
            value *= _MULTIPLIERS[suffix]
        return int(value)
    except (ValueError, TypeError):
        return None


def normalize_timer_to_seconds(text: str) -> Optional[int]:
    """Parse timer strings like '1d 2h 30m', '45m 10s', '2h' → seconds."""
    if not text:
        return None
    text = text.strip()
    m = _TIMER_PATTERN.match(text)
    if not m or not any(m.groups()):
        return None
    days = int(m.group(1) or 0)
    hours = int(m.group(2) or 0)
    minutes = int(m.group(3) or 0)
    seconds = int(m.group(4) or 0)
    total = days * 86400 + hours * 3600 + minutes * 60 + seconds
    return total if total > 0 else None


def normalize_percentage(text: str) -> Optional[float]:
    """Parse '73%' → 73.0."""
    if not text:
        return None
    m = _PERCENT_PATTERN.search(text)
    if not m:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def normalize_fraction(text: str) -> Optional[tuple[int, int]]:
    """Parse '2/3' → (2, 3)."""
    if not text:
        return None
    m = _FRACTION_PATTERN.search(text)
    if not m:
        return None
    try:
        return int(m.group(1)), int(m.group(2))
    except ValueError:
        return None


def normalize_stars(text: str) -> Optional[int]:
    """Parse '3 stars', '2★' → int."""
    if not text:
        return None
    m = _STAR_PATTERN.search(text.lower())
    if m:
        v = int(m.group(1))
        return v if 0 <= v <= 3 else None
    # bare digits 0-3 as fallback
    stripped = text.strip()
    if stripped in ("0", "1", "2", "3"):
        return int(stripped)
    return None


def normalize_th_level(text: str) -> Optional[int]:
    """Parse 'TH12', 'Town Hall 12', '12' → 12."""
    if not text:
        return None
    m = re.search(r"(?:th|town\s*hall)\s*(\d{1,2})", text, re.IGNORECASE)
    if m:
        v = int(m.group(1))
        return v if 1 <= v <= 17 else None
    if text.strip().isdigit():
        v = int(text.strip())
        return v if 1 <= v <= 17 else None
    return None


def normalize_troop_count(text: str) -> Optional[tuple[int, int]]:
    """Parse housing-space display like '240/300' → (used, capacity)."""
    return normalize_fraction(text)


def clean_ocr_noise(text: str) -> str:
    """Remove common OCR artefacts (stray pipes, odd punctuation)."""
    text = re.sub(r"[|}{\\]", "", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()
