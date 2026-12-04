"""Tests for OCR text normalization utilities."""
import pytest
from backend.services.ocr_normalizer import (
    normalize_resource, normalize_timer_to_seconds, normalize_percentage,
    normalize_fraction, normalize_stars, normalize_th_level,
    normalize_troop_count, clean_ocr_noise,
)


class TestNormalizeResource:
    def test_plain_number(self):
        assert normalize_resource("1234567") == 1234567

    def test_comma_separated(self):
        assert normalize_resource("1,234,567") == 1234567

    def test_k_suffix(self):
        assert normalize_resource("500K") == 500_000

    def test_m_suffix(self):
        assert normalize_resource("1.5M") == 1_500_000

    def test_b_suffix(self):
        assert normalize_resource("2B") == 2_000_000_000

    def test_lowercase_suffix(self):
        assert normalize_resource("750k") == 750_000

    def test_empty(self):
        assert normalize_resource("") is None

    def test_non_numeric(self):
        assert normalize_resource("abc") is None

    def test_zero(self):
        assert normalize_resource("0") == 0


class TestNormalizeTimer:
    def test_full_format(self):
        assert normalize_timer_to_seconds("1d 2h 30m 10s") == 95410

    def test_hours_minutes(self):
        assert normalize_timer_to_seconds("2h 30m") == 9000

    def test_minutes_seconds(self):
        assert normalize_timer_to_seconds("3m 45s") == 225

    def test_days_only(self):
        assert normalize_timer_to_seconds("3d") == 259200

    def test_hours_only(self):
        assert normalize_timer_to_seconds("5h") == 18000

    def test_empty(self):
        assert normalize_timer_to_seconds("") is None

    def test_zero_time(self):
        assert normalize_timer_to_seconds("0s") is None


class TestNormalizePercentage:
    def test_integer_percent(self):
        assert normalize_percentage("73%") == 73.0

    def test_float_percent(self):
        assert normalize_percentage("54.3%") == 54.3

    def test_no_percent(self):
        assert normalize_percentage("73") is None

    def test_embedded(self):
        assert normalize_percentage("Destruction: 43%") == 43.0


class TestNormalizeFraction:
    def test_basic(self):
        assert normalize_fraction("2/3") == (2, 3)

    def test_with_spaces(self):
        assert normalize_fraction("5 / 10") == (5, 10)

    def test_no_fraction(self):
        assert normalize_fraction("42") is None


class TestNormalizeStars:
    def test_star_text(self):
        assert normalize_stars("3 stars") == 3

    def test_star_symbol(self):
        assert normalize_stars("2★") == 2

    def test_zero(self):
        assert normalize_stars("0") == 0

    def test_out_of_range(self):
        assert normalize_stars("4") is None


class TestNormalizeTH:
    def test_th_prefix(self):
        assert normalize_th_level("TH12") == 12

    def test_town_hall_text(self):
        assert normalize_th_level("Town Hall 10") == 10

    def test_bare_number(self):
        assert normalize_th_level("9") == 9

    def test_out_of_range(self):
        assert normalize_th_level("TH18") is None

    def test_empty(self):
        assert normalize_th_level("") is None


class TestCleanOcrNoise:
    def test_removes_pipes(self):
        assert "|" not in clean_ocr_noise("1,234|567")

    def test_collapses_spaces(self):
        assert "  " not in clean_ocr_noise("hello   world")

    def test_strips(self):
        assert clean_ocr_noise("  hi  ") == "hi"
