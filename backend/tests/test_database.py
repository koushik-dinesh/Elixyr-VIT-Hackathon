"""
Database persistence and repository tests.
Uses in-memory SQLite to avoid touching elixyr.db.
"""
import pytest
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from ..database.models import Base
from ..database.repositories import (
    upsert_player, get_player, create_session, end_session, get_session,
    record_event, event_exists, record_battle, get_player_battles,
    upsert_player_memory, get_player_memory, record_agent_run, get_session_agent_runs,
    save_upgrade_recommendation, get_player_upgrades, purge_old_events,
)
from ..schemas.player import PlayerProfile, TroopInfo, HeroInfo


TEST_TAG = "#TEST1234"


def _make_profile(tag: str = TEST_TAG, th: int = 10) -> PlayerProfile:
    return PlayerProfile(
        tag=tag,
        name="TestChief",
        town_hall_level=th,
        exp_level=100,
        trophies=2500,
        troops=[TroopInfo(name="Barbarian", level=8, max_level=12)],
        heroes=[HeroInfo(name="Barbarian King", level=40, max_level=100, is_sleeping=False)],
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


@pytest.mark.asyncio
async def test_upsert_player_creates(db):
    player = await upsert_player(db, _make_profile())
    assert player.tag == TEST_TAG
    assert player.name == "TestChief"
    assert player.town_hall_level == 10


@pytest.mark.asyncio
async def test_upsert_player_updates(db):
    await upsert_player(db, _make_profile(th=10))
    updated = await upsert_player(db, _make_profile(th=11))
    assert updated.town_hall_level == 11


@pytest.mark.asyncio
async def test_get_player_existing(db):
    await upsert_player(db, _make_profile())
    player = await get_player(db, TEST_TAG)
    assert player is not None
    assert player.tag == TEST_TAG


@pytest.mark.asyncio
async def test_get_player_missing(db):
    result = await get_player(db, "#MISSING")
    assert result is None


@pytest.mark.asyncio
async def test_create_and_get_session(db):
    await upsert_player(db, _make_profile())
    session = await create_session(db, TEST_TAG, is_replay=False)
    assert session.id is not None
    fetched = await get_session(db, session.id)
    assert fetched is not None
    assert fetched.player_tag == TEST_TAG
    assert not fetched.is_replay


@pytest.mark.asyncio
async def test_end_session(db):
    await upsert_player(db, _make_profile())
    session = await create_session(db, TEST_TAG)
    assert session.ended_at is None
    await end_session(db, session.id)
    fetched = await get_session(db, session.id)
    assert fetched.ended_at is not None


@pytest.mark.asyncio
async def test_record_event_and_dedup(db):
    await upsert_player(db, _make_profile())
    s = await create_session(db, TEST_TAG)
    event = await record_event(db, s.id, "SCREEN_CHANGED", "HOME_VILLAGE")
    assert event.id is not None

    exists = await event_exists(db, event.id)
    assert exists

    not_exists = await event_exists(db, str(uuid.uuid4()))
    assert not not_exists


@pytest.mark.asyncio
async def test_record_battle_and_fetch(db):
    await upsert_player(db, _make_profile())
    s = await create_session(db, TEST_TAG)
    battle = await record_battle(db, s.id, TEST_TAG, stars=3, destruction=100.0)
    assert battle.stars_earned == 3

    battles = await get_player_battles(db, TEST_TAG)
    assert len(battles) == 1
    assert battles[0].destruction_percent == 100.0


@pytest.mark.asyncio
async def test_player_memory_upsert(db):
    await upsert_player(db, _make_profile())
    memory = await upsert_player_memory(
        db, TEST_TAG,
        playstyle="war",
        preferred_army=[{"troop": "Dragon", "frequency": 0.8}],
        battle_outcomes=[{"stars": 3, "was_war": True}],
    )
    assert memory.playstyle == "war"

    fetched = await get_player_memory(db, TEST_TAG)
    assert fetched is not None
    assert fetched.playstyle == "war"


@pytest.mark.asyncio
async def test_upgrade_recommendation(db):
    await upsert_player(db, _make_profile())
    rec = await save_upgrade_recommendation(
        db, TEST_TAG,
        item_name="Cannon", item_type="defense",
        from_level=14, to_level=15,
        gold_cost=5_000_000, elixir_cost=0, dark_elixir_cost=0,
        builder_time_hours=168,
    )
    assert rec.id is not None

    upgrades = await get_player_upgrades(db, TEST_TAG, include_completed=False)
    assert len(upgrades) == 1
    assert upgrades[0].item_name == "Cannon"


@pytest.mark.asyncio
async def test_agent_run_record(db):
    await upsert_player(db, _make_profile())
    s = await create_session(db, TEST_TAG)
    wid = str(uuid.uuid4())
    run = await record_agent_run(db, s.id, wid, "Scout", "completed")
    assert run.agent_name == "Scout"

    runs = await get_session_agent_runs(db, s.id)
    assert len(runs) == 1


@pytest.mark.asyncio
async def test_purge_old_events(db):
    # Events should be purged when old enough — here we use days=0 to clear all
    await upsert_player(db, _make_profile())
    s = await create_session(db, TEST_TAG)
    await record_event(db, s.id, "SCREEN_CHANGED", "HOME_VILLAGE")
    deleted = await purge_old_events(db, days=0)
    assert deleted >= 1
