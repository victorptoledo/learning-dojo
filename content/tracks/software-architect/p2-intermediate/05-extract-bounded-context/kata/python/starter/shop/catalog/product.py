from dataclasses import dataclass


@dataclass
class Product:
    """The legacy product: one class for everybody. After the split it is only an import format."""

    sku: str
    name: str
    description: str
    price_cents: int
    discontinued: bool
    weight_grams: int
    bin_location: str
    stock_on_hand: int


class ProductRepository:
    """The shared store both services write to."""

    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def save(self, product: Product) -> None:
        self._products[product.sku] = product

    def find(self, sku: str) -> Product | None:
        return self._products.get(sku)
