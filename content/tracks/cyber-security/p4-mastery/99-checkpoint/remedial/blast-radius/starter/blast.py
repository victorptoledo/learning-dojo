"""Finds out what a stolen session has touched."""

from datetime import datetime
from typing import NamedTuple


class Event(NamedTuple):
    at: datetime
    session: str
    action: str
    target: str


class Report(NamedTuple):
    sessions: list[str]
    read: list[int]
    changed: list[int]
    deadline: datetime | None


def stolen_sessions(events: list[Event], first: str, since: datetime) -> dict[str, datetime]:
    raise NotImplementedError("todo stolen_sessions")


def report(events: list[Event], first: str, since: datetime, until: datetime) -> Report:
    raise NotImplementedError("todo report")
