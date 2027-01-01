"""Orders, events and what can go wrong with them. Written for you."""

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

MAX_ATTEMPTS = 3


class CamelModel(BaseModel):
    """The names are `total_cents` in Python and `totalCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class NewOrder(CamelModel):
    """The body of POST /orders."""

    customer: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    total_cents: Annotated[int, Field(gt=0)]


@dataclass(frozen=True, slots=True)
class Order:
    id: int
    customer: str
    total_cents: int


@dataclass(frozen=True, slots=True)
class OutboxEvent:
    """An event waiting to be published, written together with the change it describes."""

    id: int
    event_id: str
    type: str
    payload: str
    published_at: datetime | None = None
    attempts: int = 0

    @property
    def is_dead(self) -> bool:
        """Parked for a human after MAX_ATTEMPTS failures."""
        return self.attempts >= MAX_ATTEMPTS

    def published(self, at: datetime) -> OutboxEvent:
        return replace(self, published_at=at)

    def failed(self) -> OutboxEvent:
        return replace(self, attempts=self.attempts + 1)


@dataclass(frozen=True, slots=True)
class RelayResult:
    """One relay run: how many events went out, and whether the run stopped on a failure."""

    published: int
    failed: bool


class OrderRefused(Exception):
    """422."""

    def __init__(self, customer: str) -> None:
        super().__init__(f"orders from {customer} are refused")


class DuplicateEvent(Exception):
    """The event id is already in the table of processed events."""
