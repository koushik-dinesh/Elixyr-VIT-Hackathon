"""
Resource affordability validator.
Synchronous, deterministic — not an LLM.
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class ResourceState:
    gold: int = 0
    elixir: int = 0
    dark_elixir: int = 0


@dataclass
class ResourceRequirement:
    gold: int = 0
    elixir: int = 0
    dark_elixir: int = 0


@dataclass
class ResourceValidationResult:
    is_affordable: bool
    violations: list[str]
    shortfall_gold: int = 0
    shortfall_elixir: int = 0
    shortfall_dark_elixir: int = 0


def validate_resources(
    state: ResourceState, requirement: ResourceRequirement
) -> ResourceValidationResult:
    violations = []
    shortfall_gold = max(0, requirement.gold - state.gold)
    shortfall_elixir = max(0, requirement.elixir - state.elixir)
    shortfall_de = max(0, requirement.dark_elixir - state.dark_elixir)

    if shortfall_gold > 0:
        violations.append(f"Insufficient gold: need {requirement.gold:,}, have {state.gold:,} (short {shortfall_gold:,})")
    if shortfall_elixir > 0:
        violations.append(f"Insufficient elixir: need {requirement.elixir:,}, have {state.elixir:,} (short {shortfall_elixir:,})")
    if shortfall_de > 0:
        violations.append(f"Insufficient dark elixir: need {requirement.dark_elixir:,}, have {state.dark_elixir:,} (short {shortfall_de:,})")

    return ResourceValidationResult(
        is_affordable=len(violations) == 0,
        violations=violations,
        shortfall_gold=shortfall_gold,
        shortfall_elixir=shortfall_elixir,
        shortfall_dark_elixir=shortfall_de,
    )
