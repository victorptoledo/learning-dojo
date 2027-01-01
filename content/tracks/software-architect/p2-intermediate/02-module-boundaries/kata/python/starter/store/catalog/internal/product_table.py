from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class ProductRow:
    """A row of the catalogue's own table. Do not change it."""

    sku: str
    title: str
    price_cents: int
    weight_grams: int
    supplier_code: str


class ProductTable:
    """The catalogue's table. Do not change it."""

    def __init__(self, products: Iterable[ProductRow]) -> None:
        self._rows = {row.sku: row for row in products}

    def find(self, sku: str) -> ProductRow | None:
        return self._rows.get(sku)
