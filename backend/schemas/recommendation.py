from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, Union
from .annotations import AnnotationSet


class RecommendationStatus(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    UNRESOLVED = "unresolved"
    IN_PROGRESS = "in_progress"


class RecommendationBase(BaseModel):
    workflow_id: str
    session_id: str
    player_tag: str
    agent: str
    confidence: float = Field(ge=0.0, le=1.0)
    evidence_refs: list[str] = []
    generated_at: str


class ApprovedRecommendation(RecommendationBase):
    status: RecommendationStatus = RecommendationStatus.APPROVED
    title: str
    summary: str
    action_steps: list[str] = []
    annotation_set: Optional[AnnotationSet] = None
    advice_line: Optional[str] = None
    revision_count: int = 0


class RejectedRecommendation(RecommendationBase):
    status: RecommendationStatus = RecommendationStatus.REJECTED
    failure_reason: str
    critic_feedback: Optional[str] = None
    validator_violations: list[str] = []
    revision_count: int = 0


class UnresolvedRecommendation(RecommendationBase):
    status: RecommendationStatus = RecommendationStatus.UNRESOLVED
    failure_reason: str = "Revision limit reached without consensus"
    critic_feedback: Optional[str] = None
    revision_count: int = 0


AnyRecommendation = Union[ApprovedRecommendation, RejectedRecommendation, UnresolvedRecommendation]
