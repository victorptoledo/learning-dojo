"""The port: everything the rest of the shop needs to know about pricing."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class Category(StrEnum):
    BOOKS = "books"
    ELECTRONICS = "electronics"
    GROCERY = "grocery"


@dataclass(frozen=True)
class PriceRequest:
    category: Category
    unit_price_cents: int
    quantity: int
    member: bool


class Pricing(Protocol):
    def price_cents(self, request: PriceRequest) -> int:
        """The price of one cart line, in cents."""
        ...
