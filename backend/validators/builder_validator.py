"""
Builder availability validator.
Synchronous, deterministic — not an LLM.
"""
from dataclasses import dataclass


@dataclass
class BuilderState:
    total_builders: int
    busy_builders: int


@dataclass
class BuilderValidationResult:
    has_free_builder: bool
    free_builders: int
    violations: list[str]


def validate_builder_availability(state: BuilderState) -> BuilderValidationResult:
    free = state.total_builders - state.busy_builders
    violations = []
    if free <= 0:
        violations.append(
            f"No free builders available: {state.busy_builders}/{state.total_builders} busy"
        )
    return BuilderValidationResult(
        has_free_builder=free > 0,
        free_builders=max(0, free),
        violations=violations,
    )


def validate_builder_count_for_th(th_level: int, claimed_builders: int) -> list[str]:
    from ..knowledge.game_data import max_builders_at_th
    max_builders = max_builders_at_th(th_level)
    if claimed_builders > max_builders:
        return [
            f"TH{th_level} supports at most {max_builders} builders, claimed {claimed_builders}"
        ]
    return []
