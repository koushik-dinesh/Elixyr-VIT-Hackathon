"""
Event emitter — derives meaningful GameEvents from successive GameObservations.

Implements deduplication and change-threshold logic so only state transitions
trigger new events, not every frame.
"""
import hashlib
import logging
from datetime import datetime, timezone
from typing import Optional

from ..schemas.game_state import ScreenType
from ..schemas.events import GameEvent, GameEventType
from ..schemas.observation import GameObservation

logger = logging.getLogger(__name__)

# Minimum resource delta (absolute) to emit a RESOURCES_OBSERVED event
_RESOURCE_DELTA_MIN = 10_000
# Minimum time gap (seconds) between repeated RESOURCES_OBSERVED events for the same session
_RESOURCE_REPEAT_MIN_SECS = 60


def _event_id(session_id: str, event_type: str, screen_type: str, suffix: str = "") -> str:
    raw = f"{session_id}:{event_type}:{screen_type}:{suffix}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


class SessionObserverState:
    """Tracks per-session state for deduplication."""

    def __init__(self):
        self.last_screen: Optional[ScreenType] = None
        self.last_resources_emitted: Optional[dict] = None
        self.last_resource_event_time: Optional[float] = None
        self.last_observation_id: Optional[str] = None


_session_states: dict[str, SessionObserverState] = {}


def get_session_state(session_id: str) -> SessionObserverState:
    if session_id not in _session_states:
        _session_states[session_id] = SessionObserverState()
    return _session_states[session_id]


def reset_session_state(session_id: str) -> None:
    _session_states.pop(session_id, None)


def derive_events(observation: GameObservation) -> list[GameEvent]:
    """
    Inspect a GameObservation and return any meaningful GameEvents it represents.

    Rules:
    - Screen change → SCREEN_CHANGED
    - Enemy base becoming visible → ENEMY_BASE_VISIBLE
    - Raid starting → RAID_STARTED
    - Raid ending → RAID_ENDED
    - Resource delta above threshold → RESOURCES_OBSERVED (rate-limited)
    - Builder becomes free → BUILDER_AVAILABLE
    - Every frame → FRAME_CAPTURED (always emitted)
    """
    events: list[GameEvent] = []
    state = get_session_state(observation.session_id)
    now = datetime.now(timezone.utc)

    base_kwargs = dict(
        session_id=observation.session_id,
        player_tag=observation.player_tag,
        screen_type=observation.screen_state,
        frame_id=observation.frame_id,
        timestamp=now.isoformat(),
        is_replay=observation.is_replay,
    )

    # Always: FRAME_CAPTURED
    events.append(GameEvent(
        event_id=_event_id(observation.session_id, "FRAME_CAPTURED", observation.screen_state.value, observation.frame_id),
        event_type=GameEventType.FRAME_CAPTURED,
        metadata={"observation_id": observation.observation_id},
        **base_kwargs,
    ))

    # Screen change
    if state.last_screen != observation.screen_state:
        events.append(GameEvent(
            event_id=_event_id(observation.session_id, "SCREEN_CHANGED", observation.screen_state.value),
            event_type=GameEventType.SCREEN_CHANGED,
            metadata={
                "from": state.last_screen.value if state.last_screen else "none",
                "to": observation.screen_state.value,
            },
            **base_kwargs,
        ))

        # Specific transitions
        if observation.screen_state == ScreenType.ENEMY_PREVIEW:
            events.append(GameEvent(
                event_id=_event_id(observation.session_id, "ENEMY_BASE_VISIBLE", observation.screen_state.value),
                event_type=GameEventType.ENEMY_BASE_VISIBLE,
                metadata={"enemy_th_level": observation.extracted_values.get("enemy_th_level")},
                **base_kwargs,
            ))

        if observation.screen_state == ScreenType.RAID_ACTIVE and state.last_screen != ScreenType.RAID_ACTIVE:
            events.append(GameEvent(
                event_id=_event_id(observation.session_id, "RAID_STARTED", observation.screen_state.value),
                event_type=GameEventType.RAID_STARTED,
                metadata={},
                **base_kwargs,
            ))

        if state.last_screen == ScreenType.RAID_ACTIVE and observation.screen_state == ScreenType.RAID_RESULT:
            events.append(GameEvent(
                event_id=_event_id(observation.session_id, "RAID_ENDED", observation.screen_state.value),
                event_type=GameEventType.RAID_ENDED,
                metadata={
                    "stars": observation.extracted_values.get("stars"),
                    "destruction": observation.extracted_values.get("destruction_percent"),
                },
                **base_kwargs,
            ))

        state.last_screen = observation.screen_state

    # Resources observed
    if observation.resources and observation.screen_state == ScreenType.HOME_VILLAGE:
        should_emit = False
        now_ts = now.timestamp()

        if state.last_resources_emitted is None:
            should_emit = True
        else:
            # Rate limit: at most once per _RESOURCE_REPEAT_MIN_SECS
            time_ok = (
                state.last_resource_event_time is None or
                (now_ts - state.last_resource_event_time) >= _RESOURCE_REPEAT_MIN_SECS
            )
            # Only if resources changed meaningfully
            prev = state.last_resources_emitted
            new_gold = observation.resources.gold or 0
            prev_gold = prev.get("gold") or 0
            delta = abs(new_gold - prev_gold)
            should_emit = time_ok and delta >= _RESOURCE_DELTA_MIN

        if should_emit:
            events.append(GameEvent(
                event_id=_event_id(observation.session_id, "RESOURCES_OBSERVED", observation.screen_state.value,
                                   str(int(now_ts))),
                event_type=GameEventType.RESOURCES_OBSERVED,
                resources=observation.resources,
                metadata={},
                **base_kwargs,
            ))
            state.last_resources_emitted = {
                "gold": observation.resources.gold,
                "elixir": observation.resources.elixir,
                "dark_elixir": observation.resources.dark_elixir,
            }
            state.last_resource_event_time = now_ts

    # Builder available
    ev = observation.extracted_values
    if ev.get("builders_busy", 1) < ev.get("builders_total", 1):
        # Only emit once per screen visit (use screen change as gate)
        if state.last_screen == ScreenType.HOME_VILLAGE:
            events.append(GameEvent(
                event_id=_event_id(observation.session_id, "BUILDER_AVAILABLE", observation.screen_state.value,
                                   str(ev.get("builders_busy", 0))),
                event_type=GameEventType.BUILDER_AVAILABLE,
                metadata={
                    "builders_busy": ev.get("builders_busy"),
                    "builders_total": ev.get("builders_total"),
                },
                **base_kwargs,
            ))

    return events
