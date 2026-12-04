"""
Clash of Clans game knowledge catalogue.
Upgrade costs and durations sourced from public game data.
CoC API does NOT provide upgrade costs/durations — this static catalogue fills that gap.
Values are approximate community-sourced data for TH levels up to 16.
"""
from __future__ import annotations
from typing import Optional


# ── Town Hall prerequisites ───────────────────────────────────────────────────

TH_LEVEL_RANGE = range(1, 17)

BUILDER_COUNT_BY_TH: dict[int, int] = {
    1: 1, 2: 2, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3,
    8: 4, 9: 4, 10: 5, 11: 5, 12: 5, 13: 5, 14: 6, 15: 6, 16: 6,
}


def max_builders_at_th(th_level: int) -> int:
    return BUILDER_COUNT_BY_TH.get(th_level, 2)


# ── Building catalogue ────────────────────────────────────────────────────────

BUILDINGS: list[dict] = [
    # Defenses
    {"name": "Cannon", "type": "defense", "max_level_by_th": {1:2, 2:3, 3:4, 4:6, 5:7, 6:8, 7:10, 8:12, 9:14, 10:16, 11:18, 12:20, 13:21, 14:21, 15:21, 16:21}},
    {"name": "Archer Tower", "type": "defense", "max_level_by_th": {1:1, 2:2, 3:3, 4:5, 5:6, 6:7, 7:9, 8:11, 9:13, 10:15, 11:17, 12:19, 13:20, 14:20, 15:21, 16:21}},
    {"name": "Mortar", "type": "defense", "max_level_by_th": {3:1, 4:2, 5:4, 6:5, 7:6, 8:8, 9:9, 10:10, 11:11, 12:12, 13:13, 14:14, 15:14, 16:14}},
    {"name": "Air Defense", "type": "defense", "max_level_by_th": {4:1, 5:3, 6:4, 7:5, 8:7, 9:8, 10:9, 11:10, 12:11, 13:11, 14:11, 15:12, 16:12}},
    {"name": "Hidden Tesla", "type": "defense", "max_level_by_th": {7:3, 8:5, 9:7, 10:9, 11:11, 12:12, 13:13, 14:14, 15:14, 16:14}},
    {"name": "X-Bow", "type": "defense", "max_level_by_th": {9:3, 10:5, 11:7, 12:9, 13:11, 14:12, 15:12, 16:12}},
    {"name": "Inferno Tower", "type": "defense", "max_level_by_th": {10:3, 11:5, 12:7, 13:9, 14:10, 15:10, 16:10}},
    {"name": "Eagle Artillery", "type": "defense", "max_level_by_th": {11:2, 12:4, 13:6, 14:7, 15:7, 16:7}},
    {"name": "Scattershot", "type": "defense", "max_level_by_th": {13:3, 14:4, 15:5, 16:5}},
    {"name": "Town Hall", "type": "building", "max_level_by_th": {1:1, 2:2, 3:3, 4:4, 5:5, 6:6, 7:7, 8:8, 9:9, 10:10, 11:11, 12:12, 13:13, 14:14, 15:15, 16:16}},
    # Resources
    {"name": "Gold Mine", "type": "resource", "max_level_by_th": {1:3, 2:5, 3:7, 4:9, 5:10, 6:11, 7:12, 8:13, 9:14, 10:14, 11:15, 12:15, 13:15, 14:15, 15:15, 16:15}},
    {"name": "Gold Storage", "type": "resource", "max_level_by_th": {1:3, 2:4, 3:5, 4:7, 5:8, 6:9, 7:11, 8:12, 9:13, 10:14, 11:15, 12:16, 13:16, 14:16, 15:16, 16:16}},
    {"name": "Elixir Collector", "type": "resource", "max_level_by_th": {1:3, 2:5, 3:7, 4:9, 5:10, 6:11, 7:12, 8:13, 9:14, 10:14, 11:15, 12:15, 13:15, 14:15, 15:15, 16:15}},
    {"name": "Elixir Storage", "type": "resource", "max_level_by_th": {1:3, 2:4, 3:5, 4:7, 5:8, 6:9, 7:11, 8:12, 9:13, 10:14, 11:15, 12:16, 13:16, 14:16, 15:16, 16:16}},
    {"name": "Dark Elixir Storage", "type": "resource", "max_level_by_th": {7:3, 8:4, 9:5, 10:6, 11:7, 12:8, 13:8, 14:8, 15:8, 16:8}},
    {"name": "Dark Elixir Drill", "type": "resource", "max_level_by_th": {7:2, 8:3, 9:5, 10:6, 11:7, 12:7, 13:8, 14:8, 15:8, 16:8}},
    # Army
    {"name": "Barracks", "type": "army", "max_level_by_th": {1:4, 2:4, 3:5, 4:6, 5:7, 6:8, 7:10, 8:11, 9:12, 10:13, 11:14, 12:15, 13:16, 14:16, 15:16, 16:16}},
    {"name": "Army Camp", "type": "army", "max_level_by_th": {1:2, 2:3, 3:4, 4:5, 5:6, 6:7, 7:8, 8:9, 9:10, 10:10, 11:10, 12:11, 13:11, 14:11, 15:11, 16:11}},
    {"name": "Spell Factory", "type": "army", "max_level_by_th": {5:1, 6:2, 7:3, 8:4, 9:5, 10:6, 11:7, 12:8, 13:9, 14:9, 15:9, 16:9}},
]

BUILDING_INDEX: dict[str, dict] = {b["name"]: b for b in BUILDINGS}


def get_building_max_level(name: str, th_level: int) -> Optional[int]:
    building = BUILDING_INDEX.get(name)
    if not building:
        return None
    return building["max_level_by_th"].get(th_level)


def get_buildings_for_th(th_level: int) -> list[dict]:
    result = []
    for b in BUILDINGS:
        max_lvl = b["max_level_by_th"].get(th_level)
        if max_lvl:
            result.append({**b, "max_level": max_lvl})
    return result


# ── Troop catalogue ───────────────────────────────────────────────────────────

TROOPS: list[dict] = [
    {"name": "Barbarian", "type": "troop", "housing_space": 1, "training_cost": "elixir", "unlock_th": 1, "max_level": 12},
    {"name": "Archer", "type": "troop", "housing_space": 1, "training_cost": "elixir", "unlock_th": 1, "max_level": 12},
    {"name": "Giant", "type": "troop", "housing_space": 5, "training_cost": "elixir", "unlock_th": 2, "max_level": 12},
    {"name": "Goblin", "type": "troop", "housing_space": 1, "training_cost": "elixir", "unlock_th": 2, "max_level": 10},
    {"name": "Wall Breaker", "type": "troop", "housing_space": 2, "training_cost": "elixir", "unlock_th": 2, "max_level": 12},
    {"name": "Balloon", "type": "troop", "housing_space": 5, "training_cost": "elixir", "unlock_th": 3, "max_level": 12},
    {"name": "Wizard", "type": "troop", "housing_space": 4, "training_cost": "elixir", "unlock_th": 4, "max_level": 12},
    {"name": "Healer", "type": "troop", "housing_space": 14, "training_cost": "elixir", "unlock_th": 5, "max_level": 10},
    {"name": "Dragon", "type": "troop", "housing_space": 20, "training_cost": "elixir", "unlock_th": 7, "max_level": 12},
    {"name": "P.E.K.K.A", "type": "troop", "housing_space": 25, "training_cost": "elixir", "unlock_th": 8, "max_level": 12},
    {"name": "Baby Dragon", "type": "troop", "housing_space": 10, "training_cost": "elixir", "unlock_th": 9, "max_level": 12},
    {"name": "Miner", "type": "troop", "housing_space": 6, "training_cost": "elixir", "unlock_th": 9, "max_level": 12},
    {"name": "Super Barbarian", "type": "super_troop", "housing_space": 1, "training_cost": "elixir", "unlock_th": 11, "max_level": 12},
    {"name": "Super Archer", "type": "super_troop", "housing_space": 1, "training_cost": "elixir", "unlock_th": 11, "max_level": 12},
    # Dark troops
    {"name": "Minion", "type": "dark_troop", "housing_space": 2, "training_cost": "dark_elixir", "unlock_th": 7, "max_level": 12},
    {"name": "Hog Rider", "type": "dark_troop", "housing_space": 5, "training_cost": "dark_elixir", "unlock_th": 7, "max_level": 14},
    {"name": "Valkyrie", "type": "dark_troop", "housing_space": 8, "training_cost": "dark_elixir", "unlock_th": 8, "max_level": 12},
    {"name": "Golem", "type": "dark_troop", "housing_space": 30, "training_cost": "dark_elixir", "unlock_th": 9, "max_level": 12},
    {"name": "Witch", "type": "dark_troop", "housing_space": 12, "training_cost": "dark_elixir", "unlock_th": 9, "max_level": 7},
    {"name": "Lava Hound", "type": "dark_troop", "housing_space": 30, "training_cost": "dark_elixir", "unlock_th": 9, "max_level": 10},
    {"name": "Bowler", "type": "dark_troop", "housing_space": 6, "training_cost": "dark_elixir", "unlock_th": 10, "max_level": 7},
    {"name": "Ice Golem", "type": "dark_troop", "housing_space": 15, "training_cost": "dark_elixir", "unlock_th": 11, "max_level": 7},
]

TROOP_INDEX: dict[str, dict] = {t["name"]: t for t in TROOPS}

HEROES: list[dict] = [
    {"name": "Barbarian King", "unlock_th": 7, "max_level": 100, "cost_per_level": "dark_elixir"},
    {"name": "Archer Queen", "unlock_th": 9, "max_level": 100, "cost_per_level": "dark_elixir"},
    {"name": "Grand Warden", "unlock_th": 11, "max_level": 65, "cost_per_level": "elixir"},
    {"name": "Royal Champion", "unlock_th": 13, "max_level": 50, "cost_per_level": "dark_elixir"},
    {"name": "Minion Prince", "unlock_th": 14, "max_level": 30, "cost_per_level": "dark_elixir"},
]

HERO_INDEX: dict[str, dict] = {h["name"]: h for h in HEROES}

SPELLS: list[dict] = [
    {"name": "Lightning Spell", "type": "spell", "housing_space": 1, "unlock_th": 5, "max_level": 12},
    {"name": "Healing Spell", "type": "spell", "housing_space": 2, "unlock_th": 5, "max_level": 10},
    {"name": "Rage Spell", "type": "spell", "housing_space": 2, "unlock_th": 6, "max_level": 7},
    {"name": "Freeze Spell", "type": "spell", "housing_space": 2, "unlock_th": 7, "max_level": 7},
    {"name": "Earthquake Spell", "type": "dark_spell", "housing_space": 1, "unlock_th": 8, "max_level": 5},
    {"name": "Haste Spell", "type": "dark_spell", "housing_space": 1, "unlock_th": 9, "max_level": 5},
    {"name": "Clone Spell", "type": "spell", "housing_space": 3, "unlock_th": 10, "max_level": 7},
    {"name": "Bat Spell", "type": "dark_spell", "housing_space": 1, "unlock_th": 10, "max_level": 5},
    {"name": "Invisibility Spell", "type": "spell", "housing_space": 1, "unlock_th": 11, "max_level": 5},
    {"name": "Recall Spell", "type": "spell", "housing_space": 2, "unlock_th": 14, "max_level": 5},
]


def get_troops_for_th(th_level: int) -> list[dict]:
    return [t for t in TROOPS if t.get("unlock_th", 99) <= th_level]


def get_heroes_for_th(th_level: int) -> list[dict]:
    return [h for h in HEROES if h.get("unlock_th", 99) <= th_level]


def get_spells_for_th(th_level: int) -> list[dict]:
    return [s for s in SPELLS if s.get("unlock_th", 99) <= th_level]


def calculate_army_housing_space(composition: dict[str, int]) -> int:
    total = 0
    for troop_name, count in composition.items():
        troop = TROOP_INDEX.get(troop_name)
        if troop:
            total += troop["housing_space"] * count
    return total


MAX_HOUSING_SPACE_BY_TH: dict[int, int] = {
    1: 20, 2: 30, 3: 60, 4: 80, 5: 135, 6: 150, 7: 200,
    8: 220, 9: 240, 10: 260, 11: 280, 12: 300, 13: 300, 14: 320, 15: 320, 16: 320,
}


def get_max_army_size(th_level: int) -> int:
    return MAX_HOUSING_SPACE_BY_TH.get(th_level, 240)


# ── Upgrade cost estimates ────────────────────────────────────────────────────
# Format: (gold_cost, elixir_cost, dark_elixir_cost, builder_hours)
# These are representative estimates used for planning only. Actual in-game costs may vary.

UPGRADE_COST_TIERS: dict[str, tuple] = {
    "low": (500_000, 500_000, 0, 24),
    "medium": (2_000_000, 2_000_000, 0, 72),
    "high": (5_000_000, 5_000_000, 0, 168),
    "elite": (10_000_000, 10_000_000, 25_000, 336),
    "hero_low": (0, 0, 10_000, 48),
    "hero_medium": (0, 0, 50_000, 96),
    "hero_high": (0, 0, 150_000, 192),
}


def estimate_upgrade_cost(item_name: str, to_level: int) -> tuple[int, int, int, float]:
    """Return (gold, elixir, dark_elixir, builder_hours) estimate for upgrade."""
    hero = HERO_INDEX.get(item_name)
    if hero:
        if to_level <= 20:
            tier = UPGRADE_COST_TIERS["hero_low"]
        elif to_level <= 50:
            tier = UPGRADE_COST_TIERS["hero_medium"]
        else:
            tier = UPGRADE_COST_TIERS["hero_high"]
        return tier[0], tier[1], tier[2], tier[3]

    if to_level <= 5:
        tier = UPGRADE_COST_TIERS["low"]
    elif to_level <= 10:
        tier = UPGRADE_COST_TIERS["medium"]
    elif to_level <= 15:
        tier = UPGRADE_COST_TIERS["high"]
    else:
        tier = UPGRADE_COST_TIERS["elite"]
    return tier[0], tier[1], tier[2], tier[3]
