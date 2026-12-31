from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Change:
    committed_at: datetime
    opened_at: datetime
    approved_at: datetime
    deployed_at: datetime


def stage_hours(changes: list[Change]) -> dict[str, float]:
    raise NotImplementedError("todo: the median hours of coding, review and release")


def bottleneck(changes: list[Change]) -> str:
    raise NotImplementedError("todo: the stage with the largest median")
