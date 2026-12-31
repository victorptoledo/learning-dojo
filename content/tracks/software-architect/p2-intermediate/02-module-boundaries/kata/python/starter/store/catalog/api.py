"""What the catalogue publishes."""

from dataclasses import dataclass
from typing import Protocol

from store.catalog.internal.product_table import ProductRow


@dataclass(frozen=True)
class ProductView:
    """A product as other modules see it."""

    sku: str
    name: str
    price_cents: int
    weight_grams: int

    @staticmethod
    def of(row: ProductRow) -> "ProductView":
        return ProductView(row.sku, row.title, row.price_cents, row.weight_grams)


class Catalog(Protocol):
    def product(self, sku: str) -> ProductView | None: ...
