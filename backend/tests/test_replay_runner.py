"""Tests for Replay Mode runner + fixtures."""
import pytest
from pathlib import Path

from backend.services.replay_runner import (
    list_available_fixtures, load_fixture, build_replay_event,
    get_demo_sequence, FIXTURES_DIR,
)


class TestFixtures:
    def test_fixtures_dir_exists(self):
        assert FIXTURES_DIR.exists(), f"fixtures/ dir missing at {FIXTURES_DIR}"

    def test_list_fixtures(self):
        names = list_available_fixtures()
        expected = {
            "home_village_demo", "war_screen_demo", "enemy_preview_demo",
            "raid_active_demo", "raid_result_demo", "unknown_screen_demo",
            "replay_sequence",
        }
        assert expected.issubset(set(names)), f"Missing fixtures: {expected - set(names)}"

    def test_load_home_fixture(self):
        f = load_fixture("home_village_demo")
        assert f["screen_type"] == "HOME_VILLAGE"
        assert f["is_replay"] is True
        assert len(f["ocr_blocks"]) > 0

    def test_load_war_fixture(self):
        f = load_fixture("war_screen_demo")
        assert f["screen_type"] == "WAR_SCREEN"

    def test_load_enemy_fixture(self):
        f = load_fixture("enemy_preview_demo")
        assert f["screen_type"] == "ENEMY_PREVIEW"

    def test_load_raid_fixture(self):
        f = load_fixture("raid_active_demo")
        assert f["screen_type"] == "RAID_ACTIVE"

    def test_load_result_fixture(self):
        f = load_fixture("raid_result_demo")
        assert f["screen_type"] == "RAID_RESULT"

    def test_load_unknown_fixture(self):
        f = load_fixture("unknown_screen_demo")
        assert f["screen_type"] == "UNKNOWN"

    def test_load_missing_raises(self):
        with pytest.raises(FileNotFoundError):
            load_fixture("does_not_exist")

    def test_replay_sequence_fixture(self):
        f = load_fixture("replay_sequence")
        assert len(f["steps"]) == 5
        screen_types = [s["screen_type"] for s in f["steps"]]
        assert "HOME_VILLAGE" in screen_types
        assert "RAID_RESULT" in screen_types


class TestBuildReplayEvent:
    def test_basic(self):
        event = build_replay_event("sess_1", "#TAG1", "HOME_VILLAGE")
        assert event["session_id"] == "sess_1"
        assert event["player_tag"] == "#TAG1"
        assert event["screen_type"] == "HOME_VILLAGE"
        assert event["is_replay"] is True
        assert "frame_id" in event
        assert "event_id" in event

    def test_custom_frame_id(self):
        event = build_replay_event("sess_1", "#TAG1", "WAR_SCREEN", frame_id="custom_frame")
        assert event["frame_id"] == "custom_frame"

    def test_with_ocr_blocks(self):
        blocks = [{"text": "Test", "x": 0.5, "y": 0.5}]
        event = build_replay_event("sess_1", "#TAG1", "RAID_ACTIVE", ocr_blocks=blocks)
        assert event["ocr_blocks"] == blocks


class TestDemoSequence:
    def test_sequence_length(self):
        seq = get_demo_sequence("sess_demo", "#TEST")
        assert len(seq) == 5

    def test_sequence_screen_types(self):
        seq = get_demo_sequence("sess_demo", "#TEST")
        screen_types = [s["screen_type"] for s in seq]
        assert screen_types == [
            "HOME_VILLAGE", "WAR_SCREEN", "ENEMY_PREVIEW", "RAID_ACTIVE", "RAID_RESULT",
        ]

    def test_all_replay_flagged(self):
        seq = get_demo_sequence("sess_demo", "#TEST")
        assert all(s["is_replay"] for s in seq)

    def test_all_have_ocr_blocks(self):
        seq = get_demo_sequence("sess_demo", "#TEST")
        for step in seq:
            assert len(step["ocr_blocks"]) > 0, f"No OCR blocks in step {step['screen_type']}"

    def test_coordinates_normalized(self):
        seq = get_demo_sequence("sess_demo", "#TEST")
        for step in seq:
            for block in step["ocr_blocks"]:
                assert 0.0 <= block["x"] <= 1.0, f"x out of range in {step['screen_type']}"
                assert 0.0 <= block["y"] <= 1.0, f"y out of range in {step['screen_type']}"
