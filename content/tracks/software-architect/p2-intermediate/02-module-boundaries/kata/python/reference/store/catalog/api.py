"""What the catalogue publishes."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ProductView:
    """A product as other modules see it."""

    sku: str
    name: str
    price_cents: int
    weight_grams: int


class Catalog(Protocol):
    def product(self, sku: str) -> ProductView | None: ...
