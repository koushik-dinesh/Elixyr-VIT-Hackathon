from enum import Enum
from pydantic import BaseModel
from typing import Optional, Any
from .game_state import ScreenType, VisualRegion, ObservedResources


class GameEventType(str, Enum):
    SCREEN_CHANGED = "SCREEN_CHANGED"
    FRAME_CAPTURED = "FRAME_CAPTURED"
    RESOURCES_OBSERVED = "RESOURCES_OBSERVED"
    ENEMY_BASE_VISIBLE = "ENEMY_BASE_VISIBLE"
    RAID_STARTED = "RAID_STARTED"
    RAID_ENDED = "RAID_ENDED"
    BUILDER_AVAILABLE = "BUILDER_AVAILABLE"
    SESSION_STARTED = "SESSION_STARTED"
    SESSION_ENDED = "SESSION_ENDED"
    REPLAY_FRAME = "REPLAY_FRAME"


class GameEvent(BaseModel):
    event_id: str
    event_type: GameEventType
    session_id: str
    player_tag: str
    screen_type: ScreenType
    frame_id: Optional[str] = None
    frame_data_b64: Optional[str] = None
    visual_regions: list[VisualRegion] = []
    resources: Optional[ObservedResources] = None
    metadata: dict = {}
    timestamp: str
    is_replay: bool = False


class WebSocketMessage(BaseModel):
    type: str
    payload: Any
    session_id: str
    timestamp: str


class AnnotationInvalidatedMessage(BaseModel):
    type: str = "annotations_invalidated"
    session_id: str
    reason: str
    previous_frame_id: Optional[str] = None
    timestamp: str
