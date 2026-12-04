"""
Hero availability and army composition validator.
Synchronous, deterministic — not an LLM.
"""
from dataclasses import dataclass
from typing import Optional
from ..knowledge.game_data import calculate_army_housing_space, get_max_army_size


@dataclass
class HeroState:
    name: str
    is_upgrading: bool
    is_sleeping: bool = False


@dataclass
class HeroValidationResult:
    all_heroes_available: bool
    unavailable_heroes: list[str]
    violations: list[str]


def validate_hero_availability(heroes: list[HeroState]) -> HeroValidationResult:
    unavailable = []
    violations = []
    for hero in heroes:
        if hero.is_upgrading:
            unavailable.append(hero.name)
            violations.append(f"{hero.name} is upgrading and cannot be deployed")
        elif hero.is_sleeping:
            unavailable.append(hero.name)
            violations.append(f"{hero.name} is regenerating and cannot be deployed")
    return HeroValidationResult(
        all_heroes_available=len(unavailable) == 0,
        unavailable_heroes=unavailable,
        violations=violations,
    )


def validate_army_composition(
    composition: dict[str, int],
    th_level: int,
    spell_composition: Optional[dict[str, int]] = None,
) -> list[str]:
    violations = []

    total_space = calculate_army_housing_space(composition)
    max_space = get_max_army_size(th_level)
    if total_space > max_space:
        violations.append(
            f"Army uses {total_space} housing space; TH{th_level} maximum is {max_space}"
        )

    # Negative counts
    for name, count in composition.items():
        if count < 0:
            violations.append(f"Invalid troop count for {name!r}: {count}")

    return violations
