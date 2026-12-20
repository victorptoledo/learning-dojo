"""The four DORA metrics from a deployment log. See README.md."""

from dataclasses import dataclass, field
from datetime import datetime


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
    raise NotImplementedError("compute the report for the window")
