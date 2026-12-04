"""
Replay Mode service — loads prerecorded fixture frames for demo/CI use.
All replay events are explicitly labeled is_replay=True.
Replay Mode must remain active until Supercell fair-play is verified for live guidance.
"""
import json
import logging
import os
from pathlib import Path
from typing import Optional
from datetime import datetime
import uuid

from ..schemas.events import GameEvent, GameEventType
from ..schemas.game_state import ScreenType, ObservedResources

logger = logging.getLogger(__name__)

FIXTURES_DIR = Path(__file__).parent.parent.parent / "fixtures"


def _load_fixture(filename: str) -> Optional[dict]:
    path = FIXTURES_DIR / filename
    if not path.exists():
        logger.warning("Fixture not found: %s", path)
        return None
    with open(path) as f:
        return json.load(f)


def build_replay_event(
    session_id: str,
    player_tag: str,
    screen_type: ScreenType,
    event_type: GameEventType = GameEventType.REPLAY_FRAME,
    resources: Optional[dict] = None,
    metadata: dict | None = None,
) -> GameEvent:
    return GameEvent(
        event_id=str(uuid.uuid4()),
        event_type=event_type,
        session_id=session_id,
        player_tag=player_tag,
        screen_type=screen_type,
        frame_id=str(uuid.uuid4()),
        resources=ObservedResources(**resources) if resources else None,
        metadata=metadata or {"source": "replay_mode", "fixture": "demo"},
        timestamp=datetime.utcnow().isoformat(),
        is_replay=True,
    )


def get_demo_sequence(session_id: str, player_tag: str) -> list[GameEvent]:
    """Build a demo replay sequence: HOME_VILLAGE → WAR_SCREEN → ENEMY_PREVIEW → RAID_ACTIVE → RAID_RESULT."""
    sequence = [
        (ScreenType.HOME_VILLAGE, GameEventType.SCREEN_CHANGED, {"gold": 1_200_000, "elixir": 950_000, "dark_elixir": 8_500}),
        (ScreenType.WAR_SCREEN, GameEventType.SCREEN_CHANGED, None),
        (ScreenType.ENEMY_PREVIEW, GameEventType.ENEMY_BASE_VISIBLE, None),
        (ScreenType.RAID_ACTIVE, GameEventType.RAID_STARTED, None),
        (ScreenType.RAID_RESULT, GameEventType.RAID_ENDED, None),
    ]
    events = []
    for screen_type, event_type, resources in sequence:
        events.append(build_replay_event(
            session_id=session_id,
            player_tag=player_tag,
            screen_type=screen_type,
            event_type=event_type,
            resources=resources,
        ))
    logger.info(
        "Demo sequence built: session=%s events=%d [REPLAY MODE]",
        session_id, len(events),
    )
    return events


def list_available_fixtures() -> list[str]:
    if not FIXTURES_DIR.exists():
        return []
    return [f.name for f in FIXTURES_DIR.iterdir() if f.suffix == ".json"]
