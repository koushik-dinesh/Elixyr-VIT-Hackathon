"""Tests for frame processor + event emitter (async, no Android/Gemini)."""
import asyncio
import pytest
import pytest_asyncio

from backend.services.frame_processor import process_frame
from backend.services.event_emitter import derive_events, reset_session_state
from backend.schemas.game_state import ScreenType
from backend.schemas.events import GameEventType


HOME_BLOCKS = [
    {"text": "Town Hall 12", "x": 0.45, "y": 0.35, "w": 0.12, "h": 0.04},
    {"text": "Gold Storage", "x": 0.20, "y": 0.55, "w": 0.10, "h": 0.03},
    {"text": "1,234,567", "x": 0.21, "y": 0.59, "w": 0.09, "h": 0.03},
    {"text": "Elixir Storage", "x": 0.70, "y": 0.55, "w": 0.10, "h": 0.03},
    {"text": "876,543", "x": 0.71, "y": 0.59, "w": 0.08, "h": 0.03},
    {"text": "Dark Elixir", "x": 0.45, "y": 0.65, "w": 0.10, "h": 0.03},
    {"text": "12,345", "x": 0.46, "y": 0.69, "w": 0.07, "h": 0.03},
    {"text": "Upgrade", "x": 0.30, "y": 0.72, "w": 0.08, "h": 0.03},
    {"text": "3h 20m", "x": 0.31, "y": 0.76, "w": 0.07, "h": 0.02},
    {"text": "Collectors", "x": 0.50, "y": 0.80, "w": 0.10, "h": 0.03},
]

RAID_BLOCKS = [
    {"text": "Troops Remaining", "x": 0.05, "y": 0.90},
    {"text": "Time Remaining", "x": 0.40, "y": 0.90},
    {"text": "2:45", "x": 0.47, "y": 0.94},
    {"text": "43%", "x": 0.76, "y": 0.94},
    {"text": "deploy", "x": 0.05, "y": 0.60},
    {"text": "stars earned", "x": 0.44, "y": 0.04},
    {"text": "destruction", "x": 0.72, "y": 0.90},
]


@pytest.mark.asyncio
async def test_process_frame_home_village():
    obs = await process_frame(
        session_id="sess_test",
        player_tag="#TEST",
        frame_id="frame_001",
        ocr_blocks=HOME_BLOCKS,
        is_replay=True,
        use_gemini=False,
    )
    assert obs.screen_state == ScreenType.HOME_VILLAGE
    assert obs.is_replay is True
    assert obs.frame_id == "frame_001"
    assert obs.player_tag == "#TEST"
    assert obs.observation_id != ""
    assert 0.0 <= obs.confidence <= 1.0


@pytest.mark.asyncio
async def test_process_frame_raid_active():
    obs = await process_frame(
        session_id="sess_test",
        player_tag="#TEST",
        frame_id="frame_002",
        ocr_blocks=RAID_BLOCKS,
        is_replay=True,
        use_gemini=False,
    )
    assert obs.screen_state == ScreenType.RAID_ACTIVE


@pytest.mark.asyncio
async def test_process_frame_empty_blocks():
    obs = await process_frame(
        session_id="sess_test",
        player_tag="#TEST",
        frame_id="frame_empty",
        ocr_blocks=[],
        is_replay=True,
        use_gemini=False,
    )
    assert obs.screen_state == ScreenType.UNKNOWN


@pytest.mark.asyncio
async def test_derive_events_frame_captured():
    obs = await process_frame(
        session_id="sess_ev_test",
        player_tag="#TEST",
        frame_id="frame_ev_001",
        ocr_blocks=HOME_BLOCKS,
        is_replay=True,
        use_gemini=False,
    )
    events = derive_events(obs)
    types = {e.event_type for e in events}
    assert GameEventType.FRAME_CAPTURED in types


@pytest.mark.asyncio
async def test_derive_events_screen_change():
    reset_session_state("sess_change_test")

    # First observation: HOME_VILLAGE
    obs1 = await process_frame(
        session_id="sess_change_test",
        player_tag="#TEST",
        frame_id="frame_c1",
        ocr_blocks=HOME_BLOCKS,
        is_replay=True,
        use_gemini=False,
    )
    events1 = derive_events(obs1)
    types1 = {e.event_type for e in events1}
    assert GameEventType.SCREEN_CHANGED in types1

    # Second observation: same screen — no second SCREEN_CHANGED
    obs2 = await process_frame(
        session_id="sess_change_test",
        player_tag="#TEST",
        frame_id="frame_c2",
        ocr_blocks=HOME_BLOCKS,
        is_replay=True,
        use_gemini=False,
    )
    events2 = derive_events(obs2)
    types2 = {e.event_type for e in events2}
    assert GameEventType.SCREEN_CHANGED not in types2


@pytest.mark.asyncio
async def test_process_frame_replay_flag():
    obs = await process_frame(
        session_id="sess_test",
        player_tag="#TEST",
        frame_id="frame_replay",
        ocr_blocks=HOME_BLOCKS,
        is_replay=True,
        use_gemini=False,
    )
    assert obs.is_replay is True
    assert obs.data_provenance.value == "replay"
