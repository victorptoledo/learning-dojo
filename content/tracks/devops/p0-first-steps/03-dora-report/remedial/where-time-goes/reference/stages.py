from dataclasses import dataclass
from datetime import datetime, timedelta
from statistics import median


@dataclass(frozen=True)
class Change:
    committed_at: datetime
    opened_at: datetime
    approved_at: datetime
    deployed_at: datetime


HOUR = timedelta(hours=1)


def stage_hours(changes: list[Change]) -> dict[str, float]:
    if not changes:
        raise ValueError("there are no changes")
    return {
        "coding": median((c.opened_at - c.committed_at) / HOUR for c in changes),
        "review": median((c.approved_at - c.opened_at) / HOUR for c in changes),
        "release": median((c.deployed_at - c.approved_at) / HOUR for c in changes),
    }


def bottleneck(changes: list[Change]) -> str:
    hours = stage_hours(changes)
    return max(hours, key=lambda stage: hours[stage])
