"""
Complete Replay Mode runner — exercises the full pipeline with pre-recorded fixtures.

Replay Mode is used:
  1. During development when no Android device is available.
  2. For demos to exercise the pipeline end-to-end.
  3. For CI testing without a real game connection.

All replay observations are tagged is_replay=True and labelled as DEMO DATA in
any output. This module never hides replay data as real observations.
"""
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "fixtures"


def list_available_fixtures() -> list[str]:
    """Return names of all fixture JSON files in the fixtures directory."""
    if not FIXTURES_DIR.exists():
        return []
    return sorted(
        f.stem for f in FIXTURES_DIR.glob("*.json")
    )


def load_fixture(name: str) -> dict:
    """Load a named fixture (without .json extension)."""
    path = FIXTURES_DIR / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Fixture not found: {path}")
    with open(path) as f:
        return json.load(f)


def build_replay_event(
    session_id: str,
    player_tag: str,
    screen_type: str,
    ocr_blocks: Optional[list[dict]] = None,
    frame_id: Optional[str] = None,
    event_id: Optional[str] = None,
    metadata: Optional[dict] = None,
    frame_width: int = 1920,
    frame_height: int = 1080,
) -> dict:
    """Build a single replay frame dict ready for the observer pipeline."""
    import uuid
    return {
        "frame_id": frame_id or f"replay_{uuid.uuid4().hex[:8]}",
        "event_id": event_id or f"ev_{uuid.uuid4().hex[:8]}",
        "session_id": session_id,
        "player_tag": player_tag,
        "screen_type": screen_type,
        "ocr_blocks": ocr_blocks or [],
        "frame_width": frame_width,
        "frame_height": frame_height,
        "metadata": metadata or {},
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "is_replay": True,
    }


def get_demo_sequence(session_id: str, player_tag: str) -> list[dict]:
    """
    Return the standard 5-step demo sequence that exercises all 6 screen states.

    OCR blocks contain plausible text with realistic layout coordinates so the
    extractor pipeline produces meaningful (though demo) values.

    IMPORTANT: All entries are marked is_replay=True. Never present as live data.
    """
    return [
        build_replay_event(
            session_id=session_id,
            player_tag=player_tag,
            screen_type="HOME_VILLAGE",
            ocr_blocks=[
                {"text": "Town Hall 12", "x": 0.45, "y": 0.35, "w": 0.12, "h": 0.04, "confidence": 0.95},
                {"text": "Gold Storage", "x": 0.20, "y": 0.55, "w": 0.10, "h": 0.03, "confidence": 0.90},
                {"text": "1,234,567", "x": 0.21, "y": 0.59, "w": 0.09, "h": 0.03, "confidence": 0.88},
                {"text": "Elixir Storage", "x": 0.70, "y": 0.55, "w": 0.10, "h": 0.03, "confidence": 0.90},
                {"text": "876,543", "x": 0.71, "y": 0.59, "w": 0.08, "h": 0.03, "confidence": 0.87},
                {"text": "Dark Elixir", "x": 0.45, "y": 0.65, "w": 0.10, "h": 0.03, "confidence": 0.85},
                {"text": "12,345", "x": 0.46, "y": 0.69, "w": 0.07, "h": 0.03, "confidence": 0.84},
                {"text": "Builder", "x": 0.80, "y": 0.10, "w": 0.08, "h": 0.03, "confidence": 0.90},
                {"text": "2/5", "x": 0.82, "y": 0.14, "w": 0.04, "h": 0.02, "confidence": 0.88},
                {"text": "Upgrade", "x": 0.30, "y": 0.72, "w": 0.08, "h": 0.03, "confidence": 0.80},
                {"text": "3h 20m", "x": 0.31, "y": 0.76, "w": 0.07, "h": 0.02, "confidence": 0.85},
            ],
            frame_id="replay_home_001",
        ),
        build_replay_event(
            session_id=session_id,
            player_tag=player_tag,
            screen_type="WAR_SCREEN",
            ocr_blocks=[
                {"text": "Clan War", "x": 0.40, "y": 0.05, "w": 0.20, "h": 0.05, "confidence": 0.95},
                {"text": "Battle Day", "x": 0.40, "y": 0.11, "w": 0.20, "h": 0.04, "confidence": 0.90},
                {"text": "Total Stars 24/50", "x": 0.35, "y": 0.20, "w": 0.30, "h": 0.04, "confidence": 0.88},
                {"text": "Attacks Remaining 3", "x": 0.35, "y": 0.26, "w": 0.30, "h": 0.04, "confidence": 0.87},
                {"text": "vs. Dragon Clan", "x": 0.35, "y": 0.32, "w": 0.30, "h": 0.04, "confidence": 0.85},
                {"text": "5h 44m", "x": 0.44, "y": 0.90, "w": 0.12, "h": 0.04, "confidence": 0.90},
                {"text": "Attack!", "x": 0.40, "y": 0.80, "w": 0.20, "h": 0.06, "confidence": 0.95},
            ],
            frame_id="replay_war_001",
        ),
        build_replay_event(
            session_id=session_id,
            player_tag=player_tag,
            screen_type="ENEMY_PREVIEW",
            ocr_blocks=[
                {"text": "Scout", "x": 0.42, "y": 0.04, "w": 0.16, "h": 0.04, "confidence": 0.90},
                {"text": "Enemy Village", "x": 0.35, "y": 0.09, "w": 0.30, "h": 0.04, "confidence": 0.88},
                {"text": "Town Hall 11", "x": 0.44, "y": 0.35, "w": 0.12, "h": 0.04, "confidence": 0.90},
                {"text": "Available Gold", "x": 0.15, "y": 0.80, "w": 0.15, "h": 0.03, "confidence": 0.87},
                {"text": "450,000", "x": 0.16, "y": 0.84, "w": 0.10, "h": 0.03, "confidence": 0.85},
                {"text": "Available Elixir", "x": 0.60, "y": 0.80, "w": 0.15, "h": 0.03, "confidence": 0.87},
                {"text": "380,000", "x": 0.61, "y": 0.84, "w": 0.10, "h": 0.03, "confidence": 0.85},
                {"text": "Start Attack", "x": 0.35, "y": 0.90, "w": 0.30, "h": 0.06, "confidence": 0.95},
                {"text": "#P2LQRV8G", "x": 0.42, "y": 0.14, "w": 0.16, "h": 0.03, "confidence": 0.80},
            ],
            frame_id="replay_enemy_001",
        ),
        build_replay_event(
            session_id=session_id,
            player_tag=player_tag,
            screen_type="RAID_ACTIVE",
            ocr_blocks=[
                {"text": "Troops Remaining", "x": 0.05, "y": 0.90, "w": 0.20, "h": 0.04, "confidence": 0.90},
                {"text": "120/240", "x": 0.06, "y": 0.94, "w": 0.10, "h": 0.03, "confidence": 0.88},
                {"text": "Time Remaining", "x": 0.40, "y": 0.90, "w": 0.20, "h": 0.04, "confidence": 0.90},
                {"text": "2:45", "x": 0.47, "y": 0.94, "w": 0.06, "h": 0.03, "confidence": 0.92},
                {"text": "Destruction", "x": 0.72, "y": 0.90, "w": 0.15, "h": 0.04, "confidence": 0.90},
                {"text": "43%", "x": 0.76, "y": 0.94, "w": 0.06, "h": 0.03, "confidence": 0.90},
                {"text": "1 ★", "x": 0.44, "y": 0.04, "w": 0.12, "h": 0.05, "confidence": 0.88},
                {"text": "Deploy", "x": 0.05, "y": 0.60, "w": 0.10, "h": 0.04, "confidence": 0.85},
            ],
            frame_id="replay_raid_001",
        ),
        build_replay_event(
            session_id=session_id,
            player_tag=player_tag,
            screen_type="RAID_RESULT",
            ocr_blocks=[
                {"text": "Attack Result", "x": 0.35, "y": 0.05, "w": 0.30, "h": 0.06, "confidence": 0.95},
                {"text": "Victory", "x": 0.40, "y": 0.13, "w": 0.20, "h": 0.06, "confidence": 0.95},
                {"text": "2 ★★", "x": 0.42, "y": 0.22, "w": 0.16, "h": 0.08, "confidence": 0.90},
                {"text": "Destruction", "x": 0.35, "y": 0.33, "w": 0.15, "h": 0.04, "confidence": 0.90},
                {"text": "78%", "x": 0.52, "y": 0.33, "w": 0.08, "h": 0.04, "confidence": 0.90},
                {"text": "Loot Earned", "x": 0.35, "y": 0.42, "w": 0.15, "h": 0.04, "confidence": 0.88},
                {"text": "Gold", "x": 0.35, "y": 0.47, "w": 0.08, "h": 0.03, "confidence": 0.87},
                {"text": "450,000", "x": 0.44, "y": 0.47, "w": 0.10, "h": 0.03, "confidence": 0.87},
                {"text": "Elixir", "x": 0.35, "y": 0.52, "w": 0.08, "h": 0.03, "confidence": 0.87},
                {"text": "380,000", "x": 0.44, "y": 0.52, "w": 0.10, "h": 0.03, "confidence": 0.87},
            ],
            frame_id="replay_result_001",
        ),
    ]


async def run_demo_sequence(
    db,
    session_id: str,
    player_tag: str,
    broadcast_fn=None,
) -> list[dict]:
    """
    Run the full demo sequence through the observer pipeline.

    broadcast_fn: optional async callable(session_id, payload) for WS delivery.
    Returns a list of observation dicts for each step.

    All observations are is_replay=True and must be labelled as DEMO DATA.
    """
    from .frame_processor import process_frame
    from .event_emitter import derive_events

    sequence = get_demo_sequence(session_id, player_tag)
    results = []

    for step in sequence:
        try:
            observation = await process_frame(
                session_id=session_id,
                player_tag=player_tag,
                frame_id=step["frame_id"],
                ocr_blocks=step.get("ocr_blocks", []),
                frame_b64=None,
                frame_width=step.get("frame_width", 1920),
                frame_height=step.get("frame_height", 1080),
                event_id=step.get("event_id"),
                is_replay=True,
                use_gemini=False,
            )
            events = derive_events(observation)

            payload = {
                "type": "observation",
                "is_replay": True,
                "demo_data": True,
                "observation": observation.model_dump(),
                "events": [e.model_dump() for e in events],
            }

            if broadcast_fn:
                await broadcast_fn(session_id, payload)

            results.append(payload)
        except Exception as exc:
            logger.error("[Replay] step %s failed: %s", step.get("frame_id"), exc)
            results.append({"error": str(exc), "frame_id": step.get("frame_id"), "is_replay": True})

    return results
