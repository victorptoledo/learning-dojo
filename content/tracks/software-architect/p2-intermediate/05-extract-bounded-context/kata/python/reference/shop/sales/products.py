from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    """A product as sales sees it: something with a name and a price."""

    sku: str
    name: str
    price_cents: int
    discontinued: bool


class Products:
    """Sales' own store."""

    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def save(self, product: Product) -> None:
        self._products[product.sku] = product

    def find(self, sku: str) -> Product | None:
        return self._products.get(sku)
