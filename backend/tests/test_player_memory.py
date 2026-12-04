"""
Player memory service tests.
"""
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from ..database.models import Base
from ..database.repositories import upsert_player
from ..schemas.player import PlayerProfile
from ..services.player_memory import (
    update_player_memory_from_battle,
    get_memory_for_agents,
    _classify_playstyle,
    _infer_preferred_army,
    PLAYSTYLE_WAR, PLAYSTYLE_FARMING, PLAYSTYLE_BALANCED,
)


@pytest.fixture
async def db():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
        await session.rollback()
    await engine.dispose()


@pytest.fixture
async def player(db):
    profile = PlayerProfile(
        tag="#TEST1234", name="Chief", town_hall_level=10,
    )
    return await upsert_player(db, profile)


def test_classify_playstyle_empty():
    assert _classify_playstyle([]) == PLAYSTYLE_BALANCED


def test_classify_playstyle_war():
    battles = [{"was_war": True, "stars": 2}] * 7 + [{"was_war": False, "stars": 2}] * 3
    assert _classify_playstyle(battles) == PLAYSTYLE_WAR


def test_classify_playstyle_farming():
    battles = [{"was_war": False, "stars": 1}] * 10
    assert _classify_playstyle(battles) == PLAYSTYLE_FARMING


def test_infer_preferred_army_empty():
    result = _infer_preferred_army([])
    assert result == []


def test_infer_preferred_army():
    battles = [
        {"army": {"Dragon": 10, "Balloon": 5}},
        {"army": {"Dragon": 10, "Healer": 2}},
    ]
    result = _infer_preferred_army(battles)
    names = [r["troop"] for r in result]
    assert "Dragon" in names
    assert result[0]["troop"] == "Dragon"  # Most used first


@pytest.mark.asyncio
async def test_update_memory_from_battle(db, player):
    battle = {"stars": 3, "destruction": 95.0, "army": {"Dragon": 10}, "was_war": True}
    memory = await update_player_memory_from_battle(db, "#TEST1234", battle)
    assert memory.player_tag == "#TEST1234"
    assert memory.playstyle is not None
    assert len(memory.recent_battle_outcomes) == 1


@pytest.mark.asyncio
async def test_memory_for_agents_none_initially(db, player):
    result = await get_memory_for_agents(db, "#TEST1234")
    assert result is None


@pytest.mark.asyncio
async def test_memory_for_agents_after_battle(db, player):
    for i in range(5):
        await update_player_memory_from_battle(
            db, "#TEST1234", {"stars": 2, "army": {"Dragon": 8}, "was_war": True}
        )
    memory = await get_memory_for_agents(db, "#TEST1234")
    assert memory is not None
    assert memory.playstyle == PLAYSTYLE_WAR
