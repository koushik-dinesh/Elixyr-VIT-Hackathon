"""
ELIXYR REST API routes — /api/v1/*
All routes under /api prefix (set in main.py).
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.db import get_db
from ..database.repositories import (
    upsert_player, get_player, create_session, end_session,
    get_session, get_active_sessions, record_event, event_exists,
    get_session_recommendations, record_battle, get_player_battles,
    save_upgrade_recommendation, get_player_upgrades,
    get_session_agent_runs, purge_old_events,
)
from ..schemas.player import PlayerProfile
from ..schemas.events import GameEvent, GameEventType
from ..services.coc_api import fetch_player_profile, fetch_clan, fetch_clan_war
from ..services.player_memory import update_player_memory_from_battle, get_memory_for_agents
from ..services.session_manager import (
    create_session_token, get_session as get_mem_session,
    get_session_by_token, invalidate_session as invalidate_mem_session,
    purge_expired_sessions,
)
from ..knowledge.game_data import (
    get_buildings_for_th, get_troops_for_th, get_heroes_for_th,
    get_spells_for_th, estimate_upgrade_cost,
)
from ..schemas.observation import GameObservation
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Health ─────────────────────────────────────────────────────────────────────

@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "ELIXYR Backend",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/ready")
async def readiness_check(db: AsyncSession = Depends(get_db)):
    # Verify DB is reachable
    try:
        await db.execute(__import__("sqlalchemy").text("SELECT 1"))
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database not ready: {e}")
    return {"status": "ready"}


# ── Players ───────────────────────────────────────────────────────────────────

class ConnectPlayerRequest(BaseModel):
    player_tag: str
    demo_mode: bool = False  # bypass CoC API; create a demo profile for local testing


def _make_demo_profile(tag: str) -> PlayerProfile:
    return PlayerProfile(
        tag=tag,
        name="Demo Chief [DEMO]",
        town_hall_level=12,
        exp_level=180,
        trophies=3200,
        war_stars=850,
        clan_name="Demo Clan",
        clan_tag="#DEMO",
    )


@router.post("/players/connect")
async def connect_player(
    body: ConnectPlayerRequest,
    db: AsyncSession = Depends(get_db),
):
    tag = body.player_tag.strip()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    tag = tag.upper()

    if body.demo_mode:
        profile = _make_demo_profile(tag)
    else:
        profile = await fetch_player_profile(tag)
        if not profile:
            raise HTTPException(
                status_code=503,
                detail="Could not fetch player profile. Verify player tag and COC_API_KEY.",
            )

    player = await upsert_player(db, profile)

    # Create a new session
    db_session = await create_session(db, player.tag, is_replay=body.demo_mode)
    mem_session = create_session_token(player.tag, db_session.id)

    return {
        "status": "connected",
        "demo_mode": body.demo_mode,
        "player": profile.model_dump(),
        "session_id": db_session.id,
        "session_token": mem_session.token,
    }


@router.get("/players/{player_tag}/profile")
async def get_player_profile(player_tag: str, db: AsyncSession = Depends(get_db)):
    tag = player_tag.strip()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    tag = tag.upper()

    # Try DB first, then CoC API
    db_player = await get_player(db, tag)
    if db_player:
        raw = json.loads(db_player.profile_json) if db_player.profile_json else {}
        return {"source": "cache", "player": raw}

    profile = await fetch_player_profile(tag)
    if not profile:
        raise HTTPException(status_code=404, detail="Player not found")

    await upsert_player(db, profile)
    return {"source": "api", "player": profile.model_dump()}


@router.get("/players/{player_tag}/memory")
async def get_player_memory_route(player_tag: str, db: AsyncSession = Depends(get_db)):
    tag = player_tag.strip()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    tag = tag.upper()

    memory = await get_memory_for_agents(db, tag)
    if not memory:
        return {"memory": None, "note": "No memory recorded yet"}
    return {"memory": memory.model_dump()}


# ── Sessions ──────────────────────────────────────────────────────────────────

class StartSessionRequest(BaseModel):
    player_tag: str
    is_replay: bool = False


@router.post("/sessions")
async def start_session(body: StartSessionRequest, db: AsyncSession = Depends(get_db)):
    tag = body.player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"

    player = await get_player(db, tag)
    if not player:
        raise HTTPException(status_code=404, detail="Player not connected. Call /players/connect first.")

    db_session = await create_session(db, tag, is_replay=body.is_replay)
    mem_session = create_session_token(tag, db_session.id, is_replay=body.is_replay)

    return {
        "session_id": db_session.id,
        "session_token": mem_session.token,
        "player_tag": tag,
        "is_replay": body.is_replay,
        "started_at": db_session.started_at.isoformat(),
    }


@router.delete("/sessions/{session_id}")
async def end_session_route(session_id: str, db: AsyncSession = Depends(get_db)):
    await end_session(db, session_id)
    invalidate_mem_session(session_id)
    return {"status": "ended", "session_id": session_id}


@router.get("/sessions")
async def list_sessions_route(
    player_tag: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    if not player_tag:
        return {"sessions": [], "note": "Provide player_tag query parameter"}

    tag = player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    sessions = await get_active_sessions(db, tag)
    return {
        "sessions": [
            {
                "session_id": s.id,
                "player_tag": s.player_tag,
                "started_at": s.started_at.isoformat(),
                "is_replay": s.is_replay,
            }
            for s in sessions
        ]
    }


# ── Events ────────────────────────────────────────────────────────────────────

@router.post("/events")
async def ingest_event(event: GameEvent, db: AsyncSession = Depends(get_db)):
    # Deduplication: reject duplicate event_ids
    if await event_exists(db, event.event_id):
        return {"status": "duplicate", "event_id": event.event_id}

    # Stale event detection: reject events older than 60s
    try:
        event_ts = datetime.fromisoformat(event.timestamp)
        age_seconds = (datetime.utcnow() - event_ts).total_seconds()
        if age_seconds > 60:
            logger.warning("Stale event rejected: event_id=%s age=%.1fs", event.event_id, age_seconds)
            return {"status": "stale", "event_id": event.event_id, "age_seconds": age_seconds}
    except ValueError:
        pass  # Malformed timestamp — allow through

    # Validate session exists
    db_session = await get_session(db, event.session_id)
    if not db_session:
        raise HTTPException(status_code=404, detail=f"Session {event.session_id!r} not found")

    # Player isolation: event player_tag must match session
    if db_session.player_tag != event.player_tag:
        raise HTTPException(status_code=403, detail="Event player_tag does not match session")

    payload = {
        "frame_id": event.frame_id,
        "resources": event.resources.model_dump() if event.resources else None,
        "metadata": event.metadata,
        "is_replay": event.is_replay,
    }

    db_event = await record_event(
        db=db,
        session_id=event.session_id,
        event_type=event.event_type.value,
        screen_type=event.screen_type.value,
        frame_id=event.frame_id,
        payload=payload,
    )

    return {
        "status": "accepted",
        "event_id": event.event_id,
        "db_event_id": db_event.id,
    }


# ── Recommendations ───────────────────────────────────────────────────────────

@router.get("/recommendations")
async def list_recommendations(
    session_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    if not session_id:
        return {"recommendations": [], "note": "Provide session_id query parameter"}

    recs = await get_session_recommendations(db, session_id)
    return {
        "recommendations": [
            {
                "id": r.id,
                "status": r.status,
                "agent": r.agent,
                "title": r.title,
                "summary": r.summary,
                "confidence": r.confidence,
                "revision_count": r.revision_count,
                "created_at": r.created_at.isoformat(),
            }
            for r in recs
        ]
    }


# ── Annotations ───────────────────────────────────────────────────────────────

@router.get("/annotations/latest")
async def get_latest_annotations(
    session_id: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    # Annotation sets are delivered via WebSocket push; this endpoint returns latest from DB
    # Full implementation in Phase 7 when agents produce real AnnotationSets
    return {
        "annotation_set": None,
        "session_id": session_id,
        "note": "Annotations delivered via WebSocket; REST polling available in Phase 7",
    }


# ── Battles ───────────────────────────────────────────────────────────────────

class RecordBattleRequest(BaseModel):
    session_id: str
    player_tag: str
    stars: int
    destruction: float
    enemy_tag: Optional[str] = None
    army_used: dict = {}
    was_war: bool = False
    is_replay: bool = False


@router.post("/battles")
async def record_battle_route(body: RecordBattleRequest, db: AsyncSession = Depends(get_db)):
    tag = body.player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"

    battle = await record_battle(
        db=db,
        session_id=body.session_id,
        player_tag=tag,
        stars=body.stars,
        destruction=body.destruction,
        enemy_tag=body.enemy_tag,
        army_used=body.army_used,
        was_war=body.was_war,
        is_replay=body.is_replay,
    )

    # Update player memory — Performance Analyst shares with both Tactician + Economy
    battle_dict = {
        "stars": body.stars,
        "destruction": body.destruction,
        "army": body.army_used,
        "was_war": body.was_war,
        "timestamp": datetime.utcnow().isoformat(),
    }
    memory = await update_player_memory_from_battle(db, tag, battle_dict)

    return {
        "status": "recorded",
        "battle_id": battle.id,
        "playstyle_updated": memory.playstyle,
    }


@router.get("/battles")
async def get_battles(
    player_tag: str = Query(...),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    tag = player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    battles = await get_player_battles(db, tag, limit=limit)
    return {
        "battles": [
            {
                "id": b.id,
                "stars": b.stars_earned,
                "destruction": b.destruction_percent,
                "enemy_tag": b.enemy_tag,
                "was_war": b.was_war_attack,
                "is_replay": b.is_replay,
                "created_at": b.created_at.isoformat(),
            }
            for b in battles
        ]
    }


# ── Upgrades ──────────────────────────────────────────────────────────────────

class UpgradeRecommendationRequest(BaseModel):
    player_tag: str
    item_name: str
    item_type: str
    from_level: int
    to_level: int


@router.post("/upgrades")
async def recommend_upgrade(body: UpgradeRecommendationRequest, db: AsyncSession = Depends(get_db)):
    tag = body.player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"

    gold, elixir, dark_elixir, hours = estimate_upgrade_cost(body.item_name, body.to_level)
    upgrade = await save_upgrade_recommendation(
        db=db,
        player_tag=tag,
        item_name=body.item_name,
        item_type=body.item_type,
        from_level=body.from_level,
        to_level=body.to_level,
        gold_cost=gold,
        elixir_cost=elixir,
        dark_elixir_cost=dark_elixir,
        builder_time_hours=hours,
    )
    return {
        "upgrade_id": upgrade.id,
        "item": body.item_name,
        "from_level": body.from_level,
        "to_level": body.to_level,
        "estimated_cost": {
            "gold": gold,
            "elixir": elixir,
            "dark_elixir": dark_elixir,
        },
        "estimated_days": round(hours / 24, 1),
    }


@router.get("/upgrades")
async def get_upgrades(
    player_tag: str = Query(...),
    include_completed: bool = Query(False),
    db: AsyncSession = Depends(get_db),
):
    tag = player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"
    upgrades = await get_player_upgrades(db, tag, include_completed=include_completed)
    return {
        "upgrades": [
            {
                "id": u.id,
                "item": u.item_name,
                "type": u.item_type,
                "from_level": u.from_level,
                "to_level": u.to_level,
                "gold_cost": u.gold_cost,
                "elixir_cost": u.elixir_cost,
                "dark_elixir_cost": u.dark_elixir_cost,
                "days": round(u.builder_time_hours / 24, 1),
                "is_completed": u.is_completed,
            }
            for u in upgrades
        ]
    }


# ── Agent Runs ────────────────────────────────────────────────────────────────

@router.get("/agent-runs")
async def get_agent_runs(
    session_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    runs = await get_session_agent_runs(db, session_id)
    return {
        "agent_runs": [
            {
                "id": r.id,
                "agent": r.agent_name,
                "status": r.status,
                "workflow_id": r.workflow_id,
                "duration_ms": r.duration_ms,
                "started_at": r.started_at.isoformat(),
                "completed_at": r.completed_at.isoformat() if r.completed_at else None,
            }
            for r in runs
        ]
    }


# ── Game Knowledge ────────────────────────────────────────────────────────────

@router.get("/knowledge/buildings")
async def get_buildings(th_level: int = Query(..., ge=1, le=16)):
    buildings = get_buildings_for_th(th_level)
    return {"th_level": th_level, "buildings": buildings}


@router.get("/knowledge/troops")
async def get_troops(th_level: int = Query(..., ge=1, le=16)):
    troops = get_troops_for_th(th_level)
    heroes = get_heroes_for_th(th_level)
    spells = get_spells_for_th(th_level)
    return {
        "th_level": th_level,
        "troops": troops,
        "heroes": heroes,
        "spells": spells,
    }


# ── Clan ──────────────────────────────────────────────────────────────────────

@router.get("/clans/{clan_tag}")
async def get_clan(clan_tag: str):
    if not clan_tag.startswith("#"):
        clan_tag = f"#{clan_tag}"
    data = await fetch_clan(clan_tag)
    if not data:
        raise HTTPException(status_code=404, detail="Clan not found")
    return data


@router.get("/clans/{clan_tag}/war")
async def get_clan_war(clan_tag: str):
    if not clan_tag.startswith("#"):
        clan_tag = f"#{clan_tag}"
    data = await fetch_clan_war(clan_tag)
    if not data:
        raise HTTPException(status_code=404, detail="No active war found")
    return data


# ── Observations ─────────────────────────────────────────────────────────────

class ObserveFrameRequest(BaseModel):
    session_id: str
    player_tag: str
    frame_id: str
    ocr_blocks: list[dict] = []
    frame_width: int = 1920
    frame_height: int = 1080
    event_id: Optional[str] = None
    is_replay: bool = False
    use_gemini: bool = True


@router.post("/observations")
async def observe_frame_route(body: ObserveFrameRequest, db: AsyncSession = Depends(get_db)):
    """
    Process one frame through the Game Observer pipeline.

    OCR blocks must come from authorized game-screen content only.
    Raw frame data (frame_b64) is accepted via WebSocket only; this REST
    endpoint accepts OCR text blocks without the raw image to avoid
    unnecessarily transmitting large payloads over REST.

    For replay frames, set is_replay=True; Gemini is not called for replay.
    """
    from ..agents.observer import observe_frame

    tag = body.player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"

    db_session = await get_session(db, body.session_id)
    if not db_session:
        raise HTTPException(status_code=404, detail=f"Session {body.session_id!r} not found")
    if db_session.player_tag != tag:
        raise HTTPException(status_code=403, detail="player_tag does not match session")

    observation, events = await observe_frame(
        db=db,
        session_id=body.session_id,
        player_tag=tag,
        frame_id=body.frame_id,
        ocr_blocks=body.ocr_blocks,
        frame_width=body.frame_width,
        frame_height=body.frame_height,
        event_id=body.event_id,
        is_replay=body.is_replay,
        use_gemini=body.use_gemini and not body.is_replay,
    )

    # Persist derived events
    for event in events:
        if not await event_exists(db, event.event_id):
            payload = {"metadata": event.metadata, "is_replay": event.is_replay}
            await record_event(
                db=db,
                session_id=event.session_id,
                event_type=event.event_type.value,
                screen_type=event.screen_type.value,
                frame_id=event.frame_id,
                payload=payload,
            )

    return {
        "observation": observation.model_dump(),
        "events_derived": len(events),
        "event_types": [e.event_type.value for e in events],
        "is_replay": body.is_replay,
    }


@router.post("/observations/replay-sequence")
async def run_replay_sequence(
    session_id: str = Body(...),
    player_tag: str = Body(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Run the standard 5-step demo sequence through the full pipeline.
    Returns labelled DEMO DATA — all observations are is_replay=True.
    """
    from ..services.replay_runner import run_demo_sequence

    tag = player_tag.strip().upper()
    if not tag.startswith("#"):
        tag = f"#{tag}"

    db_session = await get_session(db, session_id)
    if not db_session:
        raise HTTPException(status_code=404, detail=f"Session {session_id!r} not found")

    results = await run_demo_sequence(db=db, session_id=session_id, player_tag=tag)
    return {
        "demo_data": True,
        "is_replay": True,
        "steps": len(results),
        "results": results,
    }


@router.get("/observations/fixtures")
async def list_fixtures():
    """Return names of available replay fixture files."""
    from ..services.replay_runner import list_available_fixtures
    return {"fixtures": list_available_fixtures()}


# ── Admin / maintenance ───────────────────────────────────────────────────────

@router.post("/admin/purge-events")
async def admin_purge_events(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    deleted = await purge_old_events(db, days=days)
    purge_expired_sessions()
    return {"deleted_events": deleted, "note": f"Events older than {days} days purged"}
