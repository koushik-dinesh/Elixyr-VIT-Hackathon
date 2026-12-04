import pytest
from backend.schemas.game_state import ScreenType, NormalizedPoint, ObservedBase
from backend.schemas.player import PlayerProfile
from backend.schemas.annotations import Annotation, AnnotationSet, PointerType, ValidationStatus
from backend.schemas.recommendation import ApprovedRecommendation, RejectedRecommendation, UnresolvedRecommendation, RecommendationStatus
from backend.schemas.events import GameEvent, GameEventType


def test_screen_type_enum():
    assert ScreenType.HOME_VILLAGE == "HOME_VILLAGE"
    assert ScreenType.UNKNOWN == "UNKNOWN"
    assert len(ScreenType) == 6


def test_normalized_point_valid():
    p = NormalizedPoint(x=0.5, y=0.75)
    assert p.x == 0.5
    assert p.y == 0.75


def test_normalized_point_bounds():
    with pytest.raises(Exception):
        NormalizedPoint(x=1.5, y=0.5)
    with pytest.raises(Exception):
        NormalizedPoint(x=0.5, y=-0.1)


def test_player_profile():
    profile = PlayerProfile(
        tag="#ABC123",
        name="TestChief",
        town_hall_level=14,
    )
    assert profile.tag == "#ABC123"
    assert profile.town_hall_level == 14


def test_annotation_creation():
    ann = Annotation(
        id="ann-1",
        pointer_type=PointerType.ARROW,
        origin=NormalizedPoint(x=0.3, y=0.4),
        target=NormalizedPoint(x=0.5, y=0.5),
        tooltip_text="Town Hall at top-right — high threat, consider surrounding air defenses first.",
        agent="scout",
        confidence=0.85,
        frame_id="frame-001",
        game_state_hash="abc123",
    )
    assert ann.validation_status == ValidationStatus.UNVERIFIED
    assert ann.confidence == 0.85


def test_recommendation_statuses():
    assert RecommendationStatus.APPROVED == "approved"
    assert RecommendationStatus.REJECTED == "rejected"
    assert RecommendationStatus.UNRESOLVED == "unresolved"
    assert RecommendationStatus.IN_PROGRESS == "in_progress"


def test_approved_recommendation():
    rec = ApprovedRecommendation(
        workflow_id="wf-1",
        session_id="sess-1",
        player_tag="#ABC",
        agent="chief_reviewer",
        confidence=0.9,
        generated_at="2026-12-05T10:00:00",
        title="Attack Strategy",
        summary="Deploy dragons from the south.",
        action_steps=["Deploy 20 Dragons at south wall"],
    )
    assert rec.status == RecommendationStatus.APPROVED


def test_unresolved_is_not_approved():
    rec = UnresolvedRecommendation(
        workflow_id="wf-2",
        session_id="sess-1",
        player_tag="#ABC",
        agent="chief_reviewer",
        confidence=0.0,
        generated_at="2026-12-05T10:00:00",
        revision_count=3,
    )
    assert rec.status == RecommendationStatus.UNRESOLVED
    assert rec.status != RecommendationStatus.APPROVED


def test_annotation_set():
    aset = AnnotationSet(
        frame_id="frame-001",
        frame_width=1080,
        frame_height=1920,
        session_id="sess-1",
        generated_at="2026-12-05T10:00:00",
        workflow_id="wf-1",
    )
    assert aset.annotations == []
