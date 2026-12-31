"""Readings of a boiler: from a CSV file to a daily report."""

import csv
import json
import os
import re
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# strptime alone would accept "2026-7-1 9:5".
LOCAL_TIME = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", re.ASCII)


@dataclass(frozen=True)
class Reading:
    """A temperature at a moment in UTC."""

    at: datetime
    celsius: float


def _parse(row: dict[str, str | None], zone: ZoneInfo) -> Reading:
    time, celsius = row["time"], row["celsius"]
    if time is None or celsius is None or not LOCAL_TIME.fullmatch(time):
        raise ValueError("bad row")
    local = datetime.strptime(time, "%Y-%m-%d %H:%M").replace(tzinfo=zone)
    return Reading(local.astimezone(UTC), float(celsius))


def read_log(path: Path, zone: str) -> tuple[list[Reading], list[int]]:
    """The good readings, and the line numbers of the bad rows."""
    readings: list[Reading] = []
    bad: list[int] = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                readings.append(_parse(row, ZoneInfo(zone)))
            except ValueError:
                bad.append(reader.line_num)
    return readings, bad


def daily_max(readings: Iterable[Reading], zone: str) -> dict[date, float]:
    """Local day -> highest temperature, days in order."""
    highest: dict[date, float] = {}
    for reading in readings:
        day = reading.at.astimezone(ZoneInfo(zone)).date()
        highest[day] = max(reading.celsius, highest.get(day, reading.celsius))
    return dict(sorted(highest.items()))


def save_report(report: dict[date, float], target: Path) -> None:
    """Replace `target` with the report as JSON, all at once."""
    handle, name = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump({day.isoformat(): value for day, value in report.items()}, file)
        os.replace(name, target)
    except BaseException:
        os.unlink(name)
        raise
