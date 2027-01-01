"""The event log, in memory. Written for you."""

from datetime import UTC, datetime, timedelta

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

EVENT_TYPES = ("order.created", "order.paid", "order.shipped")
SEED_START = datetime(2026, 5, 1, 8, tzinfo=UTC)


class CamelModel(BaseModel):
    """The names are `occurred_at` in Python and `occurredAt` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class Event(CamelModel):
    """Something that happened in the shop. Events can arrive late, so ids and times disagree."""

    id: int
    type: str
    subject: str
    occurred_at: datetime


class InvalidCursor(Exception):
    """A cursor that cannot be decoded, was tampered with, or belongs to another query."""


class InvalidParameter(Exception):
    def __init__(self, parameter: str, message: str) -> None:
        super().__init__(message)
        self.parameter = parameter


class EventStore:
    """Seeded with 50 events (ids 1 to 50) of three types; their times are shuffled and some are
    equal, as with events that arrive late."""

    def __init__(self) -> None:
        self._events = [
            Event(
                id=i,
                type=EVENT_TYPES[i % 3],
                subject=f"order-{1000 + i}",
                occurred_at=SEED_START + timedelta(minutes=i * 7 % 50 // 2),
            )
            for i in range(1, 51)
        ]

    def all(self) -> list[Event]:
        """Every event, in insertion order. Ordering and paging are the API's job."""
        return list(self._events)

    def append(self, type: str, subject: str) -> Event:
        """A new event that happens now: it is the newest of all."""
        event = Event(
            id=len(self._events) + 1, type=type, subject=subject, occurred_at=datetime.now(UTC)
        )
        self._events.append(event)
        return event
