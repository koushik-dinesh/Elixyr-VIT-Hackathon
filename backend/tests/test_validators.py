"""
Deterministic validator tests.
These never make LLM or network calls.
"""
import pytest
from datetime import datetime

from ..validators.resource_validator import ResourceState, ResourceRequirement, validate_resources
from ..validators.builder_validator import BuilderState, validate_builder_availability, validate_builder_count_for_th
from ..validators.hero_validator import HeroState, validate_hero_availability, validate_army_composition
from ..validators.scheduling_engine import UpgradeCandidate, schedule_upgrades, schedule_result_to_dict
from ..knowledge.game_data import (
    get_building_max_level, get_buildings_for_th, get_troops_for_th,
    get_heroes_for_th, calculate_army_housing_space, get_max_army_size,
    estimate_upgrade_cost,
)


# ── Resource validator ─────────────────────────────────────────────────────────

def test_resources_affordable():
    result = validate_resources(
        ResourceState(gold=5_000_000, elixir=3_000_000, dark_elixir=10_000),
        ResourceRequirement(gold=2_000_000, elixir=1_000_000, dark_elixir=5_000),
    )
    assert result.is_affordable
    assert result.violations == []


def test_resources_insufficient_gold():
    result = validate_resources(
        ResourceState(gold=100_000, elixir=5_000_000, dark_elixir=50_000),
        ResourceRequirement(gold=5_000_000, elixir=0, dark_elixir=0),
    )
    assert not result.is_affordable
    assert result.shortfall_gold == 4_900_000
    assert len(result.violations) == 1


def test_resources_multiple_shortfalls():
    result = validate_resources(
        ResourceState(gold=0, elixir=0, dark_elixir=0),
        ResourceRequirement(gold=1, elixir=1, dark_elixir=1),
    )
    assert not result.is_affordable
    assert len(result.violations) == 3


# ── Builder validator ──────────────────────────────────────────────────────────

def test_builder_free():
    result = validate_builder_availability(BuilderState(total_builders=4, busy_builders=2))
    assert result.has_free_builder
    assert result.free_builders == 2


def test_builder_all_busy():
    result = validate_builder_availability(BuilderState(total_builders=4, busy_builders=4))
    assert not result.has_free_builder
    assert len(result.violations) == 1


def test_builder_count_exceeds_th():
    violations = validate_builder_count_for_th(th_level=5, claimed_builders=4)
    assert len(violations) > 0  # TH5 has max 3 builders


def test_builder_count_valid():
    violations = validate_builder_count_for_th(th_level=10, claimed_builders=5)
    assert violations == []


# ── Hero validator ─────────────────────────────────────────────────────────────

def test_heroes_all_available():
    heroes = [
        HeroState("Barbarian King", is_upgrading=False),
        HeroState("Archer Queen", is_upgrading=False),
    ]
    result = validate_hero_availability(heroes)
    assert result.all_heroes_available
    assert result.unavailable_heroes == []


def test_hero_upgrading_unavailable():
    heroes = [HeroState("Barbarian King", is_upgrading=True)]
    result = validate_hero_availability(heroes)
    assert not result.all_heroes_available
    assert "Barbarian King" in result.unavailable_heroes


def test_army_composition_valid():
    composition = {"Barbarian": 20, "Archer": 20, "Giant": 10}
    violations = validate_army_composition(composition, th_level=8)
    assert violations == []


def test_army_composition_exceeds_capacity():
    composition = {"Dragon": 20}  # 20 * 20 = 400 housing space
    violations = validate_army_composition(composition, th_level=8)
    assert len(violations) > 0
    assert "housing space" in violations[0]


# ── Scheduling engine ──────────────────────────────────────────────────────────

def test_schedule_simple():
    candidates = [
        UpgradeCandidate("Cannon", "defense", 14, 15, gold_cost=5_000_000, elixir_cost=0, dark_elixir_cost=0, builder_hours=168),
        UpgradeCandidate("Mortar", "defense", 11, 12, gold_cost=3_000_000, elixir_cost=0, dark_elixir_cost=0, builder_hours=96),
    ]
    result = schedule_upgrades(
        candidates,
        available_builders=2,
        available_gold=10_000_000,
        available_elixir=10_000_000,
        available_dark_elixir=50_000,
        horizon_days=7,
    )
    assert len(result.scheduled) == 2
    assert result.unschedulable == []
    assert result.total_gold_required == 8_000_000


def test_schedule_resource_limited():
    candidates = [
        UpgradeCandidate("Cannon", "defense", 14, 15, gold_cost=5_000_000, elixir_cost=0, dark_elixir_cost=0, builder_hours=24),
    ]
    result = schedule_upgrades(
        candidates,
        available_builders=1,
        available_gold=1_000_000,  # Not enough
        available_elixir=0,
        available_dark_elixir=0,
    )
    assert len(result.scheduled) == 0
    assert len(result.unschedulable) == 1
    assert "insufficient resources" in result.unschedulable[0]


def test_schedule_horizon_exceeded():
    candidates = [
        UpgradeCandidate("Eagle Artillery", "defense", 6, 7, gold_cost=0, elixir_cost=5_000_000, dark_elixir_cost=0, builder_hours=240),
    ]
    result = schedule_upgrades(
        candidates,
        available_builders=1,
        available_gold=0,
        available_elixir=10_000_000,
        available_dark_elixir=0,
        horizon_days=7,  # 240h > 168h (7d)
    )
    assert len(result.scheduled) == 0
    assert "7-day horizon" in result.unschedulable[0]


def test_schedule_result_to_dict():
    result = schedule_upgrades(
        [UpgradeCandidate("Cannon", "defense", 14, 15, 2_000_000, 0, 0, 24)],
        available_builders=1, available_gold=5_000_000, available_elixir=0, available_dark_elixir=0,
    )
    d = schedule_result_to_dict(result)
    assert "scheduled" in d
    assert "note" in d
    assert "not globally optimal" in d["note"]


# ── Game knowledge ─────────────────────────────────────────────────────────────

def test_building_max_level():
    max_lvl = get_building_max_level("Cannon", th_level=10)
    assert max_lvl == 16


def test_building_not_available_at_low_th():
    max_lvl = get_building_max_level("X-Bow", th_level=7)
    assert max_lvl is None


def test_buildings_for_th():
    buildings = get_buildings_for_th(10)
    names = [b["name"] for b in buildings]
    assert "Cannon" in names
    assert "X-Bow" in names
    assert "Eagle Artillery" not in names  # Unlocks at TH11


def test_troops_for_th():
    troops = get_troops_for_th(9)
    names = [t["name"] for t in troops]
    assert "Dragon" in names
    assert "Miner" in names


def test_heroes_for_th():
    heroes = get_heroes_for_th(10)
    names = [h["name"] for h in heroes]
    assert "Barbarian King" in names
    assert "Archer Queen" in names
    assert "Grand Warden" not in names  # TH11


def test_army_housing_space():
    space = calculate_army_housing_space({"Barbarian": 10, "Dragon": 2})
    assert space == 10 * 1 + 2 * 20  # 50


def test_max_army_size_th10():
    assert get_max_army_size(10) == 260


def test_estimate_upgrade_cost():
    gold, elixir, de, hours = estimate_upgrade_cost("Cannon", to_level=15)
    assert gold > 0
    assert hours > 0
