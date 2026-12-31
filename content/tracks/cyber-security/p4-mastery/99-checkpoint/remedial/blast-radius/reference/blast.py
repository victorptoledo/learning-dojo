"""Finds out what a stolen session has touched."""

import re
from datetime import datetime, timedelta
from typing import NamedTuple

TIME_TO_TELL = timedelta(hours=72)
CUSTOMER = re.compile(r"customer/([0-9]+)")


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
    stolen = {first: since}
    # In the order of time, a session is known as stolen before it can create the next one.
    for event in sorted(events, key=lambda event: event.at):
        if event.action == "create_session" and event.session in stolen and event.at >= stolen[event.session]:
            stolen.setdefault(event.target, event.at)
    return stolen


def _customers(events: list[Event], actions: set[str]) -> list[int]:
    matches = (CUSTOMER.fullmatch(event.target) for event in events if event.action in actions)
    return sorted({int(match[1]) for match in matches if match})


def report(events: list[Event], first: str, since: datetime, until: datetime) -> Report:
    known = [event for event in events if event.at <= until]
    stolen = stolen_sessions(known, first, since)
    touched = [e for e in known if e.session in stolen and e.at >= stolen[e.session]]
    read = _customers(touched, {"read", "change"})
    return Report(
        sessions=sorted(stolen),
        read=read,
        changed=_customers(touched, {"change"}),
        deadline=until + TIME_TO_TELL if read else None,
    )
