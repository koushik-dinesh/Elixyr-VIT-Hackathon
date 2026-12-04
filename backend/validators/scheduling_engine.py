"""
Greedy 7-day upgrade scheduler.
Deterministic, not an LLM. Does not claim global optimality.
Produces a feasible plan given observed resources and builder count.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timedelta


@dataclass
class UpgradeCandidate:
    item_name: str
    item_type: str
    from_level: int
    to_level: int
    gold_cost: int
    elixir_cost: int
    dark_elixir_cost: int
    builder_hours: float
    priority: int = 5  # 1=highest, 10=lowest


@dataclass
class ScheduledUpgrade:
    item_name: str
    item_type: str
    from_level: int
    to_level: int
    builder_index: int
    start_time: datetime
    end_time: datetime
    gold_cost: int
    elixir_cost: int
    dark_elixir_cost: int


@dataclass
class ScheduleResult:
    scheduled: list[ScheduledUpgrade]
    unschedulable: list[str]
    horizon_days: int
    total_gold_required: int
    total_elixir_required: int
    total_dark_elixir_required: int


def schedule_upgrades(
    candidates: list[UpgradeCandidate],
    available_builders: int,
    available_gold: int,
    available_elixir: int,
    available_dark_elixir: int,
    horizon_days: int = 7,
    start_time: Optional[datetime] = None,
) -> ScheduleResult:
    if start_time is None:
        start_time = datetime.utcnow()

    horizon_end = start_time + timedelta(days=horizon_days)

    # Builder free-time tracking: each slot = when this builder becomes free
    builder_free_at: list[datetime] = [start_time] * max(1, available_builders)

    # Sort by priority then builder time (shorter upgrades first within same priority)
    sorted_candidates = sorted(candidates, key=lambda c: (c.priority, c.builder_hours))

    scheduled: list[ScheduledUpgrade] = []
    unschedulable: list[str] = []
    remaining_gold = available_gold
    remaining_elixir = available_elixir
    remaining_de = available_dark_elixir

    for candidate in sorted_candidates:
        # Resource check
        if (
            remaining_gold < candidate.gold_cost
            or remaining_elixir < candidate.elixir_cost
            or remaining_de < candidate.dark_elixir_cost
        ):
            unschedulable.append(f"{candidate.item_name} (insufficient resources)")
            continue

        # Find the earliest free builder
        earliest_builder = min(range(len(builder_free_at)), key=lambda i: builder_free_at[i])
        builder_start = builder_free_at[earliest_builder]
        builder_end = builder_start + timedelta(hours=candidate.builder_hours)

        if builder_end > horizon_end:
            unschedulable.append(f"{candidate.item_name} (exceeds {horizon_days}-day horizon)")
            continue

        scheduled.append(ScheduledUpgrade(
            item_name=candidate.item_name,
            item_type=candidate.item_type,
            from_level=candidate.from_level,
            to_level=candidate.to_level,
            builder_index=earliest_builder + 1,
            start_time=builder_start,
            end_time=builder_end,
            gold_cost=candidate.gold_cost,
            elixir_cost=candidate.elixir_cost,
            dark_elixir_cost=candidate.dark_elixir_cost,
        ))

        # Update state
        builder_free_at[earliest_builder] = builder_end
        remaining_gold -= candidate.gold_cost
        remaining_elixir -= candidate.elixir_cost
        remaining_de -= candidate.dark_elixir_cost

    return ScheduleResult(
        scheduled=scheduled,
        unschedulable=unschedulable,
        horizon_days=horizon_days,
        total_gold_required=sum(s.gold_cost for s in scheduled),
        total_elixir_required=sum(s.elixir_cost for s in scheduled),
        total_dark_elixir_required=sum(s.dark_elixir_cost for s in scheduled),
    )


def schedule_result_to_dict(result: ScheduleResult) -> dict:
    return {
        "scheduled": [
            {
                "item": s.item_name,
                "type": s.item_type,
                "from_level": s.from_level,
                "to_level": s.to_level,
                "builder": s.builder_index,
                "start": s.start_time.isoformat(),
                "end": s.end_time.isoformat(),
                "days": round((s.end_time - s.start_time).total_seconds() / 86400, 1),
                "gold_cost": s.gold_cost,
                "elixir_cost": s.elixir_cost,
                "dark_elixir_cost": s.dark_elixir_cost,
            }
            for s in result.scheduled
        ],
        "unschedulable": result.unschedulable,
        "horizon_days": result.horizon_days,
        "total_gold": result.total_gold_required,
        "total_elixir": result.total_elixir_required,
        "total_dark_elixir": result.total_dark_elixir_required,
        "note": "Greedy plan — not globally optimal. Does not claim optimality.",
    }
