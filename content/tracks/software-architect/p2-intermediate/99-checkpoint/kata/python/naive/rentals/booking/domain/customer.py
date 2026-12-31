"""Customers in booking's own words, and in the CRM's."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol

from legacy.crm import CrmClient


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


def is_known(crm: CrmClient, customer_id: str) -> bool:
    return crm.fetch_customer(customer_id) is not None
