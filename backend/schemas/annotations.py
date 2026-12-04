from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional
from .game_state import NormalizedPoint


class PointerType(str, Enum):
    ARROW = "arrow"
    CIRCLE = "circle"
    REGION = "region"
    NUMBERED_MARKER = "numbered_marker"
    LABEL = "label"


class ValidationStatus(str, Enum):
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    DISPUTED = "disputed"


class Annotation(BaseModel):
    id: str
    pointer_type: PointerType
    origin: NormalizedPoint
    target: Optional[NormalizedPoint] = None
    radius: Optional[float] = None
    number: Optional[int] = None
    color: str = "#DC143C"
    label: Optional[str] = None
    tooltip_text: str
    advice_line: Optional[str] = None
    agent: str
    confidence: float = Field(ge=0.0, le=1.0)
    validation_status: ValidationStatus = ValidationStatus.UNVERIFIED
    structure_id: Optional[str] = None
    frame_id: str
    game_state_hash: str


class AnnotationSet(BaseModel):
    frame_id: str
    frame_width: int
    frame_height: int
    session_id: str
    annotations: list[Annotation] = []
    advice_line: Optional[str] = None
    generated_at: str
    workflow_id: str
    is_replay: bool = False
