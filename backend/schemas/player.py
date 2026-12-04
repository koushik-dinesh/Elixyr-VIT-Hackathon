from pydantic import BaseModel, Field
from typing import Optional


class TroopInfo(BaseModel):
    name: str
    level: int
    max_level: int


class HeroInfo(BaseModel):
    name: str
    level: int
    max_level: int
    is_sleeping: bool = False


class SpellInfo(BaseModel):
    name: str
    level: int
    max_level: int


class PlayerProfile(BaseModel):
    tag: str
    name: str
    town_hall_level: int = Field(ge=1, le=17)
    exp_level: int = 1
    trophies: int = 0
    war_stars: int = 0
    clan_name: Optional[str] = None
    clan_tag: Optional[str] = None
    troops: list[TroopInfo] = []
    heroes: list[HeroInfo] = []
    spells: list[SpellInfo] = []
    builder_count: int = Field(default=2, ge=1, le=6)
    fetched_at: Optional[str] = None


class PlayerMemoryRecord(BaseModel):
    player_tag: str
    playstyle: Optional[str] = None
    preferred_army_compositions: list[dict] = []
    recent_battle_outcomes: list[dict] = []
    upgrade_history: list[dict] = []
    last_updated: Optional[str] = None
