"""
Player memory service — builds and updates the adaptive player profile.
Used by Performance Analyst to share insights with both Tactician and Economy agents.
"""
import json
import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.repositories import get_player_memory, upsert_player_memory
from ..schemas.player import PlayerMemoryRecord

logger = logging.getLogger(__name__)

PLAYSTYLE_WAR = "war"
PLAYSTYLE_FARMING = "farming"
PLAYSTYLE_TROPHY = "trophy"
PLAYSTYLE_BALANCED = "balanced"


def _classify_playstyle(battle_outcomes: list[dict]) -> str:
    if not battle_outcomes:
        return PLAYSTYLE_BALANCED

    war_battles = sum(1 for b in battle_outcomes if b.get("was_war", False))
    war_ratio = war_battles / len(battle_outcomes)

    three_star_rate = sum(
        1 for b in battle_outcomes if b.get("stars", 0) == 3
    ) / max(len(battle_outcomes), 1)

    if war_ratio >= 0.6:
        return PLAYSTYLE_WAR
    if three_star_rate >= 0.7:
        return PLAYSTYLE_TROPHY
    if war_ratio < 0.2:
        return PLAYSTYLE_FARMING
    return PLAYSTYLE_BALANCED


def _infer_preferred_army(battle_outcomes: list[dict]) -> list[dict]:
    """Infer preferred army compositions from battle history."""
    army_counts: dict[str, int] = {}
    for battle in battle_outcomes:
        army = battle.get("army", {})
        for troop_name, count in army.items():
            army_counts[troop_name] = army_counts.get(troop_name, 0) + count

    if not army_counts:
        return []

    total_uses = sum(army_counts.values())
    return [
        {"troop": name, "frequency": round(count / total_uses, 2)}
        for name, count in sorted(army_counts.items(), key=lambda x: -x[1])[:5]
    ]


async def update_player_memory_from_battle(
    db: AsyncSession,
    player_tag: str,
    battle_result: dict,
) -> PlayerMemoryRecord:
    memory = await get_player_memory(db, player_tag)
    existing_outcomes: list[dict] = []
    upgrade_history: list[dict] = []

    if memory:
        existing_outcomes = json.loads(memory.battle_outcomes_json or "[]")
        upgrade_history = json.loads(memory.upgrade_history_json or "[]")

    existing_outcomes.append(battle_result)
    # Keep last 50 battles
    existing_outcomes = existing_outcomes[-50:]

    playstyle = _classify_playstyle(existing_outcomes)
    preferred_army = _infer_preferred_army(existing_outcomes)

    updated = await upsert_player_memory(
        db=db,
        player_tag=player_tag,
        playstyle=playstyle,
        preferred_army=preferred_army,
        battle_outcomes=existing_outcomes,
        upgrade_history=upgrade_history,
    )

    logger.info(
        "Player memory updated: player=%s playstyle=%s battles=%d",
        player_tag, playstyle, len(existing_outcomes),
    )

    return PlayerMemoryRecord(
        player_tag=player_tag,
        playstyle=playstyle,
        preferred_army_compositions=preferred_army,
        recent_battle_outcomes=existing_outcomes[-10:],
        upgrade_history=upgrade_history,
        last_updated=updated.last_updated.isoformat() if updated.last_updated else None,
    )


async def get_memory_for_agents(
    db: AsyncSession, player_tag: str
) -> Optional[PlayerMemoryRecord]:
    """Return the current memory record for use by Tactician and Economy agents."""
    memory = await get_player_memory(db, player_tag)
    if not memory:
        return None
    return PlayerMemoryRecord(
        player_tag=player_tag,
        playstyle=memory.playstyle,
        preferred_army_compositions=json.loads(memory.preferred_army_json or "[]"),
        recent_battle_outcomes=json.loads(memory.battle_outcomes_json or "[]")[-10:],
        upgrade_history=json.loads(memory.upgrade_history_json or "[]"),
        last_updated=memory.last_updated.isoformat() if memory.last_updated else None,
    )
