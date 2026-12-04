from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
from .game_state import ScreenType, NormalizedPoint, VisualRegion, ObservedResources


class HomeVillageSubState(str, Enum):
    IDLE = "idle"
    BUILDER_BUSY = "builder_busy"
    UPGRADE_AVAILABLE = "upgrade_available"
    TROOPS_TRAINING = "troops_training"


class WarSubState(str, Enum):
    PREPARATION = "preparation"
    BATTLE_DAY = "battle_day"
    WAR_ENDED = "war_ended"


class RaidSubState(str, Enum):
    DEPLOYING = "deploying"
    IN_PROGRESS = "in_progress"
    SPELL_PHASE = "spell_phase"


class DataProvenance(str, Enum):
    OCR = "ocr"
    GEMINI = "gemini"
    HEURISTIC = "heuristic"
    REPLAY = "replay"
    MANUAL = "manual"


class VisualStructureObservation(BaseModel):
    structure_id: str
    structure_type: str
    label: Optional[str] = None
    normalized_position: NormalizedPoint
    region: Optional[VisualRegion] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    attributes: dict = {}


class ClassificationResult(BaseModel):
    screen_type: ScreenType
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    method: DataProvenance = DataProvenance.HEURISTIC
    sub_state: Optional[str] = None
    indicators: list[str] = []


class OCRBlock(BaseModel):
    text: str
    normalized_position: NormalizedPoint
    region: Optional[VisualRegion] = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    parsed_value: Optional[dict] = None


class GameObservation(BaseModel):
    observation_id: str
    event_id: Optional[str] = None
    player_tag: str
    session_id: str
    frame_id: str
    screen_state: ScreenType
    contextual_sub_state: Optional[str] = None
    timestamp: str

    # Extracted values keyed by field name (e.g. "gold": 1200000)
    extracted_values: dict = {}

    # Detected on-screen structures with normalized coordinates
    visual_structures: list[VisualStructureObservation] = []

    # Raw OCR blocks
    ocr_blocks: list[OCRBlock] = []

    # Resources parsed from OCR
    resources: Optional[ObservedResources] = None

    data_provenance: DataProvenance = DataProvenance.HEURISTIC
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)

    # Fields the observer could not read
    missing_information: list[str] = []

    # Non-fatal errors during processing
    processing_errors: list[str] = []

    is_replay: bool = False
    frame_width: Optional[int] = None
    frame_height: Optional[int] = None


class ObserverStatus(BaseModel):
    is_running: bool
    current_screen: ScreenType = ScreenType.UNKNOWN
    session_id: Optional[str] = None
    frames_processed: int = 0
    last_observation_at: Optional[str] = None
    is_replay: bool = False
    errors: list[str] = []
