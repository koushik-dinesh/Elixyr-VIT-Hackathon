from typing import TypedDict, Optional, Union, Annotated
from typing import Literal
from ..schemas.game_state import ScreenType, ObservedBase
from ..schemas.player import PlayerProfile, PlayerMemoryRecord
from ..schemas.annotations import AnnotationSet
from ..schemas.recommendation import ApprovedRecommendation, RejectedRecommendation, UnresolvedRecommendation
import operator


class AgentActivity(TypedDict):
    agent_name: str
    action: str
    timestamp: str
    status: str
    details: Optional[str]


class CandidateRecommendation(TypedDict):
    workflow_id: str
    agent: str
    title: str
    summary: str
    action_steps: list
    annotation_set: Optional[dict]
    advice_line: Optional[str]
    confidence: float
    evidence_refs: list


class CriticFeedback(TypedDict):
    workflow_id: str
    issues: list
    suggestions: list
    overall_assessment: str
    requires_revision: bool


class ValidatorResult(TypedDict):
    workflow_id: str
    passed: bool
    violations: list
    warnings: list


class ElixyrState(TypedDict):
    event_id: str
    session_id: str
    workflow_id: str
    player_tag: str
    player_snapshot: Optional[PlayerProfile]
    current_screen: ScreenType
    current_frame_id: Optional[str]
    observations: Annotated[list[ObservedBase], operator.add]
    evidence_refs: Annotated[list[str], operator.add]
    base_observation: Optional[dict]
    annotation_set: Optional[AnnotationSet]
    candidate_recommendation: Optional[CandidateRecommendation]
    critic_feedback: Optional[CriticFeedback]
    validator_result: Optional[ValidatorResult]
    final_recommendation: Optional[Union[ApprovedRecommendation, RejectedRecommendation, UnresolvedRecommendation]]
    player_memory: Optional[PlayerMemoryRecord]
    agent_activity_log: Annotated[list[AgentActivity], operator.add]
    revision_count: int
    final_status: Literal["approved", "rejected", "unresolved", "in_progress"]
    is_replay: bool
    error: Optional[str]
