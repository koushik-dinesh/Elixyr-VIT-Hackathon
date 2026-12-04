"""Tests for screen classification (heuristic tier)."""
import pytest
from backend.services.screen_classifier import classify_from_ocr_text
from backend.schemas.game_state import ScreenType


class TestClassifyFromOCR:
    def test_home_village_gold(self):
        result = classify_from_ocr_text("gold mine elixir collector town hall builders upgrade")
        assert result.screen_type == ScreenType.HOME_VILLAGE
        assert result.confidence > 0.5

    def test_war_screen_clan_war(self):
        result = classify_from_ocr_text("clan war battle day total stars attacks remaining")
        assert result.screen_type == ScreenType.WAR_SCREEN
        assert result.confidence > 0.3

    def test_enemy_preview_scout(self):
        result = classify_from_ocr_text("scout enemy village start attack defense log")
        assert result.screen_type == ScreenType.ENEMY_PREVIEW
        assert result.confidence > 0.3

    def test_raid_active(self):
        result = classify_from_ocr_text("troops remaining time remaining deploy destruction")
        assert result.screen_type == ScreenType.RAID_ACTIVE
        assert result.confidence > 0.5

    def test_raid_result_victory(self):
        result = classify_from_ocr_text("attack result victory you earned loot earned")
        assert result.screen_type == ScreenType.RAID_RESULT
        assert result.confidence > 0.4

    def test_unknown_empty(self):
        result = classify_from_ocr_text("")
        assert result.screen_type == ScreenType.UNKNOWN
        assert result.confidence == 0.0

    def test_unknown_unrelated(self):
        result = classify_from_ocr_text("loading please wait")
        assert result.screen_type == ScreenType.UNKNOWN

    def test_raid_active_beats_home(self):
        # RAID_ACTIVE keywords should win over HOME_VILLAGE keywords
        result = classify_from_ocr_text("troops remaining time remaining stars earned destruction deploy next wave")
        assert result.screen_type == ScreenType.RAID_ACTIVE

    def test_confidence_range(self):
        result = classify_from_ocr_text("clan war battle day")
        assert 0.0 <= result.confidence <= 1.0

    def test_indicators_populated(self):
        result = classify_from_ocr_text("clan war battle day total stars attacks remaining")
        assert len(result.indicators) > 0
