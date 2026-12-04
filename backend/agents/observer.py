"""
Game Observer agent — backend entry point for frame processing.

This agent receives frames (or replay events), runs the full pipeline,
derives game events, and stores the resulting GameObservation.

It does NOT automate game inputs, does NOT retain raw frames, and does NOT
process content from unrelated apps or personal notifications.
"""
import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from ..schemas.observation import GameObservation
from ..schemas.events import GameEvent
from ..services.frame_processor import process_frame
from ..services.event_emitter import derive_events

logger = logging.getLogger(__name__)


async def observe_frame(
    db: AsyncSession,
    session_id: str,
    player_tag: str,
    frame_id: str,
    ocr_blocks: list[dict],
    frame_b64: Optional[str] = None,
    frame_width: int = 1920,
    frame_height: int = 1080,
    event_id: Optional[str] = None,
    is_replay: bool = False,
    use_gemini: bool = True,
) -> tuple[GameObservation, list[GameEvent]]:
    """
    Full observation pipeline for one frame.

    Returns the structured GameObservation and the derived GameEvents.
    Callers are responsible for persisting both and broadcasting events
    over WebSocket.
    """
    observation = await process_frame(
        session_id=session_id,
        player_tag=player_tag,
        frame_id=frame_id,
        ocr_blocks=ocr_blocks,
        frame_b64=frame_b64,
        frame_width=frame_width,
        frame_height=frame_height,
        event_id=event_id,
        is_replay=is_replay,
        use_gemini=use_gemini,
    )

    events = derive_events(observation)

    if observation.processing_errors:
        logger.warning(
            "[Observer] session=%s frame=%s errors=%s",
            session_id, frame_id, observation.processing_errors,
        )

    return observation, events


async def observe_replay_event(
    db: AsyncSession,
    session_id: str,
    player_tag: str,
    replay_fixture: dict,
) -> tuple[GameObservation, list[GameEvent]]:
    """
    Process a single replay fixture entry through the observation pipeline.
    Marks the observation as is_replay=True; never calls Gemini.
    """
    return await observe_frame(
        db=db,
        session_id=session_id,
        player_tag=player_tag,
        frame_id=replay_fixture.get("frame_id", "replay_frame"),
        ocr_blocks=replay_fixture.get("ocr_blocks", []),
        frame_b64=None,
        frame_width=replay_fixture.get("frame_width", 1920),
        frame_height=replay_fixture.get("frame_height", 1080),
        event_id=replay_fixture.get("event_id"),
        is_replay=True,
        use_gemini=False,
    )
