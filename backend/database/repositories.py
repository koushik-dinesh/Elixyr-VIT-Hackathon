import json
import uuid
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import select, delete, and_
from sqlalchemy.ext.asyncio import AsyncSession

from .models import (
    Player, Session, GameEventRecord, Recommendation,
    BattleResult, PlayerMemory, AgentRun, UpgradeRecord,
)
from ..schemas.player import PlayerProfile


def _now_iso() -> str:
    return datetime.utcnow().isoformat()


# ── Player ────────────────────────────────────────────────────────────────────

async def upsert_player(db: AsyncSession, profile: PlayerProfile) -> Player:
    result = await db.execute(select(Player).where(Player.tag == profile.tag))
    player = result.scalar_one_or_none()
    now = datetime.utcnow()
    if player:
        player.name = profile.name
        player.town_hall_level = profile.town_hall_level
        player.exp_level = profile.exp_level
        player.trophies = profile.trophies
        player.clan_name = profile.clan_name
        player.clan_tag = profile.clan_tag
        player.profile_json = json.dumps(profile.model_dump())
        player.updated_at = now
    else:
        player = Player(
            tag=profile.tag,
            name=profile.name,
            town_hall_level=profile.town_hall_level,
            exp_level=profile.exp_level,
            trophies=profile.trophies,
            clan_name=profile.clan_name,
            clan_tag=profile.clan_tag,
            profile_json=json.dumps(profile.model_dump()),
            created_at=now,
            updated_at=now,
        )
        db.add(player)
    await db.flush()
    return player


async def get_player(db: AsyncSession, player_tag: str) -> Optional[Player]:
    result = await db.execute(select(Player).where(Player.tag == player_tag))
    return result.scalar_one_or_none()


# ── Session ───────────────────────────────────────────────────────────────────

async def create_session(
    db: AsyncSession,
    player_tag: str,
    is_replay: bool = False,
    metadata: dict | None = None,
) -> Session:
    session = Session(
        id=str(uuid.uuid4()),
        player_tag=player_tag,
        started_at=datetime.utcnow(),
        is_replay=is_replay,
        metadata_json=json.dumps(metadata or {}),
    )
    db.add(session)
    await db.flush()
    return session


async def end_session(db: AsyncSession, session_id: str) -> None:
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    if session:
        session.ended_at = datetime.utcnow()
        await db.flush()


async def get_session(db: AsyncSession, session_id: str) -> Optional[Session]:
    result = await db.execute(select(Session).where(Session.id == session_id))
    return result.scalar_one_or_none()


async def get_active_sessions(db: AsyncSession, player_tag: str) -> list[Session]:
    result = await db.execute(
        select(Session).where(
            and_(Session.player_tag == player_tag, Session.ended_at.is_(None))
        )
    )
    return list(result.scalars().all())


# ── GameEvent ─────────────────────────────────────────────────────────────────

async def record_event(
    db: AsyncSession,
    session_id: str,
    event_type: str,
    screen_type: str,
    frame_id: Optional[str] = None,
    payload: dict | None = None,
) -> GameEventRecord:
    event = GameEventRecord(
        id=str(uuid.uuid4()),
        session_id=session_id,
        event_type=event_type,
        screen_type=screen_type,
        frame_id=frame_id,
        payload_json=json.dumps(payload or {}),
        timestamp=datetime.utcnow(),
    )
    db.add(event)
    await db.flush()
    return event


async def event_exists(db: AsyncSession, event_id: str) -> bool:
    result = await db.execute(
        select(GameEventRecord.id).where(GameEventRecord.id == event_id)
    )
    return result.scalar_one_or_none() is not None


# ── Recommendation ────────────────────────────────────────────────────────────

async def save_recommendation(
    db: AsyncSession,
    workflow_id: str,
    session_id: str,
    player_tag: str,
    status: str,
    agent: str,
    title: Optional[str] = None,
    summary: Optional[str] = None,
    failure_reason: Optional[str] = None,
    confidence: float = 0.0,
    revision_count: int = 0,
    payload: dict | None = None,
) -> Recommendation:
    rec = Recommendation(
        id=str(uuid.uuid4()),
        workflow_id=workflow_id,
        session_id=session_id,
        player_tag=player_tag,
        status=status,
        agent=agent,
        title=title,
        summary=summary,
        failure_reason=failure_reason,
        confidence=confidence,
        revision_count=revision_count,
        payload_json=json.dumps(payload or {}),
        created_at=datetime.utcnow(),
    )
    db.add(rec)
    await db.flush()
    return rec


async def get_session_recommendations(
    db: AsyncSession, session_id: str
) -> list[Recommendation]:
    result = await db.execute(
        select(Recommendation)
        .where(Recommendation.session_id == session_id)
        .order_by(Recommendation.created_at.desc())
    )
    return list(result.scalars().all())


# ── BattleResult ──────────────────────────────────────────────────────────────

async def record_battle(
    db: AsyncSession,
    session_id: str,
    player_tag: str,
    stars: int,
    destruction: float,
    enemy_tag: Optional[str] = None,
    army_used: dict | None = None,
    was_war: bool = False,
    is_replay: bool = False,
) -> BattleResult:
    battle = BattleResult(
        id=str(uuid.uuid4()),
        session_id=session_id,
        player_tag=player_tag,
        enemy_tag=enemy_tag,
        stars_earned=stars,
        destruction_percent=destruction,
        army_used_json=json.dumps(army_used or {}),
        was_war_attack=was_war,
        is_replay=is_replay,
        created_at=datetime.utcnow(),
    )
    db.add(battle)
    await db.flush()
    return battle


async def get_player_battles(
    db: AsyncSession, player_tag: str, limit: int = 20
) -> list[BattleResult]:
    result = await db.execute(
        select(BattleResult)
        .where(BattleResult.player_tag == player_tag)
        .order_by(BattleResult.created_at.desc())
        .limit(limit)
    )
    return list(result.scalars().all())


# ── PlayerMemory ──────────────────────────────────────────────────────────────

async def get_player_memory(
    db: AsyncSession, player_tag: str
) -> Optional[PlayerMemory]:
    result = await db.execute(
        select(PlayerMemory).where(PlayerMemory.player_tag == player_tag)
    )
    return result.scalar_one_or_none()


async def upsert_player_memory(
    db: AsyncSession,
    player_tag: str,
    playstyle: Optional[str] = None,
    preferred_army: list[dict] | None = None,
    battle_outcomes: list[dict] | None = None,
    upgrade_history: list[dict] | None = None,
) -> PlayerMemory:
    result = await db.execute(
        select(PlayerMemory).where(PlayerMemory.player_tag == player_tag)
    )
    memory = result.scalar_one_or_none()
    if memory:
        if playstyle is not None:
            memory.playstyle = playstyle
        if preferred_army is not None:
            memory.preferred_army_json = json.dumps(preferred_army)
        if battle_outcomes is not None:
            memory.battle_outcomes_json = json.dumps(battle_outcomes)
        if upgrade_history is not None:
            memory.upgrade_history_json = json.dumps(upgrade_history)
        memory.last_updated = datetime.utcnow()
    else:
        memory = PlayerMemory(
            player_tag=player_tag,
            playstyle=playstyle,
            preferred_army_json=json.dumps(preferred_army or []),
            battle_outcomes_json=json.dumps(battle_outcomes or []),
            upgrade_history_json=json.dumps(upgrade_history or []),
            last_updated=datetime.utcnow(),
        )
        db.add(memory)
    await db.flush()
    return memory


# ── AgentRun ──────────────────────────────────────────────────────────────────

async def record_agent_run(
    db: AsyncSession,
    session_id: str,
    workflow_id: str,
    agent_name: str,
    status: str,
    input_data: dict | None = None,
    output_data: dict | None = None,
    duration_ms: Optional[int] = None,
    completed_at: Optional[datetime] = None,
) -> AgentRun:
    run = AgentRun(
        id=str(uuid.uuid4()),
        session_id=session_id,
        workflow_id=workflow_id,
        agent_name=agent_name,
        status=status,
        input_json=json.dumps(input_data or {}),
        output_json=json.dumps(output_data or {}),
        duration_ms=duration_ms,
        started_at=datetime.utcnow(),
        completed_at=completed_at,
    )
    db.add(run)
    await db.flush()
    return run


async def get_session_agent_runs(
    db: AsyncSession, session_id: str
) -> list[AgentRun]:
    result = await db.execute(
        select(AgentRun)
        .where(AgentRun.session_id == session_id)
        .order_by(AgentRun.started_at.asc())
    )
    return list(result.scalars().all())


# ── UpgradeRecord ─────────────────────────────────────────────────────────────

async def save_upgrade_recommendation(
    db: AsyncSession,
    player_tag: str,
    item_name: str,
    item_type: str,
    from_level: int,
    to_level: int,
    gold_cost: int = 0,
    elixir_cost: int = 0,
    dark_elixir_cost: int = 0,
    builder_time_hours: float = 0.0,
) -> UpgradeRecord:
    rec = UpgradeRecord(
        id=str(uuid.uuid4()),
        player_tag=player_tag,
        item_name=item_name,
        item_type=item_type,
        from_level=from_level,
        to_level=to_level,
        gold_cost=gold_cost,
        elixir_cost=elixir_cost,
        dark_elixir_cost=dark_elixir_cost,
        builder_time_hours=builder_time_hours,
        recommended_at=datetime.utcnow(),
        is_completed=False,
    )
    db.add(rec)
    await db.flush()
    return rec


async def get_player_upgrades(
    db: AsyncSession, player_tag: str, include_completed: bool = False
) -> list[UpgradeRecord]:
    stmt = select(UpgradeRecord).where(UpgradeRecord.player_tag == player_tag)
    if not include_completed:
        stmt = stmt.where(UpgradeRecord.is_completed.is_(False))
    stmt = stmt.order_by(UpgradeRecord.recommended_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


# ── Data retention ────────────────────────────────────────────────────────────

async def purge_old_events(db: AsyncSession, days: int = 30) -> int:
    cutoff = datetime.utcnow() - timedelta(days=days)
    result = await db.execute(
        delete(GameEventRecord).where(GameEventRecord.timestamp < cutoff)
    )
    await db.flush()
    return result.rowcount
