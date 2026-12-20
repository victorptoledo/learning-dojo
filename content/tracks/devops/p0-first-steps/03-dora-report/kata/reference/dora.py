"""The four DORA metrics from a deployment log. See README.md."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from statistics import median


@dataclass(frozen=True)
class Deployment:
    deployed_at: datetime
    commit_times: list[datetime] = field(default_factory=list)
    failed: bool = False
    restored_at: datetime | None = None


@dataclass(frozen=True)
class Report:
    deployments: int
    per_week: float
    lead_time_hours: float | None
    change_failure_rate: float | None
    time_to_restore_hours: float | None
    unresolved_failures: int


def four_keys(deployments: list[Deployment], start: datetime, end: datetime) -> Report:
    """The four keys for the deployments with start <= deployed_at < end."""
    if end <= start:
        raise ValueError("the window must end after it starts")
    window = [d for d in deployments if start <= d.deployed_at < end]
    weeks = (end - start) / timedelta(weeks=1)
    lead = [_hours(d.deployed_at - commit) for d in window for commit in d.commit_times]
    failed = [d for d in window if d.failed]
    restored = [
        _hours(d.restored_at - d.deployed_at)
        for d in failed
        if d.restored_at is not None
    ]
    return Report(
        deployments=len(window),
        per_week=len(window) / weeks,
        lead_time_hours=median(lead) if lead else None,
        change_failure_rate=len(failed) / len(window) if window else None,
        time_to_restore_hours=median(restored) if restored else None,
        unresolved_failures=sum(1 for d in failed if d.restored_at is None),
    )


def _hours(delta: timedelta) -> float:
    return delta / timedelta(hours=1)
