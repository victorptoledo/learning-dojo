"""Customers in booking's own words."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol


class Standing(Enum):
    GOOD = auto()
    SUSPENDED = auto()
    CLOSED = auto()


@dataclass(frozen=True)
class Customer:
    id: str
    display_name: str
    standing: Standing
    credit_limit_cents: int
    business: bool


class CustomerDirectory(Protocol):
    """Port: where booking finds its customers."""

    def find(self, customer_id: str) -> Customer | None: ...
