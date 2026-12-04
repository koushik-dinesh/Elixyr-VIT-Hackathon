from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional


class ScreenType(str, Enum):
    HOME_VILLAGE = "HOME_VILLAGE"
    WAR_SCREEN = "WAR_SCREEN"
    ENEMY_PREVIEW = "ENEMY_PREVIEW"
    RAID_ACTIVE = "RAID_ACTIVE"
    RAID_RESULT = "RAID_RESULT"
    UNKNOWN = "UNKNOWN"


class NormalizedPoint(BaseModel):
    x: float = Field(ge=0.0, le=1.0)
    y: float = Field(ge=0.0, le=1.0)


class VisualRegion(BaseModel):
    top_left: NormalizedPoint
    bottom_right: NormalizedPoint
    structure_id: Optional[str] = None
    label: Optional[str] = None


class FrameMetadata(BaseModel):
    frame_id: str
    session_id: str
    width: int
    height: int
    captured_at: str
    screen_type: ScreenType = ScreenType.UNKNOWN
    is_replay: bool = False


class ObservedResources(BaseModel):
    gold: Optional[int] = None
    elixir: Optional[int] = None
    dark_elixir: Optional[int] = None
    builder_potions: Optional[int] = None
    observation_confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class ObservedBase(BaseModel):
    frame_id: str
    screen_type: ScreenType
    visual_regions: list[VisualRegion] = []
    ocr_text_blocks: list[dict] = []
    resources: Optional[ObservedResources] = None
    observation_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
