"""Readings of a boiler: from a CSV file to a daily report."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


@dataclass(frozen=True)
class Reading:
    """A temperature at a moment in UTC."""

    at: datetime
    celsius: float


def read_log(path: Path, zone: str) -> tuple[list[Reading], list[int]]:
    """The good readings, and the line numbers of the bad rows."""
    raise NotImplementedError("todo: write read_log()")


def daily_max(readings: Iterable[Reading], zone: str) -> dict[date, float]:
    """Local day -> highest temperature, days in order."""
    raise NotImplementedError("todo: write daily_max()")


def save_report(report: dict[date, float], target: Path) -> None:
    """Replace `target` with the report as JSON, all at once."""
    raise NotImplementedError("todo: write save_report()")
