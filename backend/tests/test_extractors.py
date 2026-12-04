"""Tests for screen-specific extractors."""
import pytest
from backend.services.extractors.home_village import HomeVillageExtractor
from backend.services.extractors.war_screen import WarScreenExtractor
from backend.services.extractors.enemy_preview import EnemyPreviewExtractor
from backend.services.extractors.raid_active import RaidActiveExtractor
from backend.services.extractors.raid_result import RaidResultExtractor
from backend.services.extractors.unknown import UnknownExtractor
from backend.services.extractors import get_extractor
from backend.schemas.game_state import ScreenType


HOME_BLOCKS = [
    {"text": "Town Hall 12", "x": 0.45, "y": 0.35, "w": 0.12, "h": 0.04, "confidence": 0.95},
    {"text": "Gold Storage", "x": 0.20, "y": 0.55, "w": 0.10, "h": 0.03, "confidence": 0.90},
    {"text": "1,234,567", "x": 0.21, "y": 0.59, "w": 0.09, "h": 0.03, "confidence": 0.88},
    {"text": "Elixir Storage", "x": 0.70, "y": 0.55, "w": 0.10, "h": 0.03, "confidence": 0.90},
    {"text": "876,543", "x": 0.71, "y": 0.59, "w": 0.08, "h": 0.03, "confidence": 0.87},
    {"text": "Dark Elixir", "x": 0.45, "y": 0.65, "w": 0.10, "h": 0.03, "confidence": 0.85},
    {"text": "12,345", "x": 0.46, "y": 0.69, "w": 0.07, "h": 0.03, "confidence": 0.84},
    {"text": "2/5 builders", "x": 0.82, "y": 0.14, "w": 0.10, "h": 0.02, "confidence": 0.88},
    {"text": "3h 20m", "x": 0.31, "y": 0.76, "w": 0.07, "h": 0.02, "confidence": 0.85},
]

WAR_BLOCKS = [
    {"text": "Clan War", "x": 0.40, "y": 0.05},
    {"text": "Battle Day", "x": 0.40, "y": 0.11},
    {"text": "Total Stars 24/50", "x": 0.35, "y": 0.20},
    {"text": "Attacks Remaining 3", "x": 0.35, "y": 0.26},
    {"text": "vs. Dragon Clan", "x": 0.35, "y": 0.32},
    {"text": "5h 44m", "x": 0.44, "y": 0.90},
]

ENEMY_BLOCKS = [
    {"text": "Scout", "x": 0.42, "y": 0.04},
    {"text": "Enemy Village", "x": 0.35, "y": 0.09},
    {"text": "Town Hall 11", "x": 0.44, "y": 0.35},
    {"text": "Available Gold", "x": 0.15, "y": 0.80},
    {"text": "450,000", "x": 0.16, "y": 0.84},
    {"text": "Available Elixir", "x": 0.60, "y": 0.80},
    {"text": "380,000", "x": 0.61, "y": 0.84},
]

RAID_BLOCKS = [
    {"text": "Time Remaining", "x": 0.40, "y": 0.90},
    {"text": "2:45", "x": 0.47, "y": 0.94},
    {"text": "43%", "x": 0.76, "y": 0.94},
    {"text": "1 ★", "x": 0.44, "y": 0.04},
    {"text": "Troops Remaining", "x": 0.05, "y": 0.90},
    {"text": "120/240", "x": 0.06, "y": 0.94},
]

RESULT_BLOCKS = [
    {"text": "Attack Result", "x": 0.35, "y": 0.05},
    {"text": "Victory", "x": 0.40, "y": 0.13},
    {"text": "2 ★★", "x": 0.42, "y": 0.22},
    {"text": "78%", "x": 0.52, "y": 0.33},
    {"text": "Gold", "x": 0.35, "y": 0.47},
    {"text": "450,000", "x": 0.44, "y": 0.47},
    {"text": "Battle Over", "x": 0.35, "y": 0.60},
]


class TestHomeVillageExtractor:
    def test_th_level(self):
        result = HomeVillageExtractor().extract(HOME_BLOCKS)
        assert result.extracted_values.get("town_hall_level") == 12

    def test_builder_counts(self):
        result = HomeVillageExtractor().extract(HOME_BLOCKS)
        assert result.extracted_values.get("builders_busy") == 2
        assert result.extracted_values.get("builders_total") == 5

    def test_upgrade_timer(self):
        result = HomeVillageExtractor().extract(HOME_BLOCKS)
        timers = result.extracted_values.get("active_upgrades", [])
        assert len(timers) > 0
        assert timers[0]["seconds_remaining"] == 12000  # 3h20m

    def test_sub_state_builder_busy(self):
        result = HomeVillageExtractor().extract(HOME_BLOCKS)
        assert result.sub_state == "builder_busy"

    def test_confidence_positive(self):
        result = HomeVillageExtractor().extract(HOME_BLOCKS)
        assert result.confidence > 0.0


class TestWarScreenExtractor:
    def test_war_phase_battle_day(self):
        result = WarScreenExtractor().extract(WAR_BLOCKS)
        assert result.extracted_values.get("war_phase") == "battle_day"
        assert result.sub_state == "battle_day"

    def test_attacks_remaining(self):
        result = WarScreenExtractor().extract(WAR_BLOCKS)
        assert result.extracted_values.get("attacks_remaining") == 3

    def test_time_remaining(self):
        result = WarScreenExtractor().extract(WAR_BLOCKS)
        assert "time_remaining_seconds" in result.extracted_values
        assert result.extracted_values["time_remaining_seconds"] > 0

    def test_enemy_clan_hint(self):
        result = WarScreenExtractor().extract(WAR_BLOCKS)
        assert "enemy_clan_hint" in result.extracted_values


class TestEnemyPreviewExtractor:
    def test_enemy_th(self):
        result = EnemyPreviewExtractor().extract(ENEMY_BLOCKS)
        assert result.extracted_values.get("enemy_th_level") == 11

    def test_available_loot(self):
        result = EnemyPreviewExtractor().extract(ENEMY_BLOCKS)
        assert result.extracted_values.get("available_gold") == 450_000
        assert result.extracted_values.get("available_elixir") == 380_000

    def test_confidence_positive(self):
        result = EnemyPreviewExtractor().extract(ENEMY_BLOCKS)
        assert result.confidence > 0.5


class TestRaidActiveExtractor:
    def test_time_remaining(self):
        result = RaidActiveExtractor().extract(RAID_BLOCKS)
        assert result.extracted_values.get("time_remaining_seconds") == 165  # 2:45

    def test_destruction(self):
        result = RaidActiveExtractor().extract(RAID_BLOCKS)
        assert result.extracted_values.get("destruction_percent") == 43.0

    def test_stars(self):
        result = RaidActiveExtractor().extract(RAID_BLOCKS)
        assert result.extracted_values.get("stars_earned") == 1

    def test_confidence_positive(self):
        result = RaidActiveExtractor().extract(RAID_BLOCKS)
        assert result.confidence > 0.5


class TestRaidResultExtractor:
    def test_stars(self):
        result = RaidResultExtractor().extract(RESULT_BLOCKS)
        assert result.extracted_values.get("stars") == 2

    def test_destruction(self):
        result = RaidResultExtractor().extract(RESULT_BLOCKS)
        assert result.extracted_values.get("destruction_percent") == 78.0

    def test_outcome(self):
        result = RaidResultExtractor().extract(RESULT_BLOCKS)
        assert result.extracted_values.get("outcome") == "victory"

    def test_gold_earned(self):
        result = RaidResultExtractor().extract(RESULT_BLOCKS)
        assert result.extracted_values.get("gold_earned") == 450_000

    def test_confidence_positive(self):
        result = RaidResultExtractor().extract(RESULT_BLOCKS)
        assert result.confidence > 0.5


class TestUnknownExtractor:
    def test_empty_values(self):
        result = UnknownExtractor().extract([])
        assert result.extracted_values == {}
        assert result.confidence == 0.0


class TestGetExtractor:
    def test_registry(self):
        for st in [ScreenType.HOME_VILLAGE, ScreenType.WAR_SCREEN, ScreenType.ENEMY_PREVIEW,
                   ScreenType.RAID_ACTIVE, ScreenType.RAID_RESULT, ScreenType.UNKNOWN]:
            extractor = get_extractor(st)
            assert extractor is not None
