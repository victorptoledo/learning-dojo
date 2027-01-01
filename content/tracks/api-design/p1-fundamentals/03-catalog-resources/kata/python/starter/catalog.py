"""The products of the shop, in memory. Written for you."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from pydantic.alias_generators import to_camel

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class CamelModel(BaseModel):
    """The names are `price_cents` in Python and `priceCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class ProductRequest(CamelModel):
    """What a client sends to create or replace a product. Every field is required."""

    name: Text
    category: Text
    price_cents: int = Field(ge=0)


class Product(CamelModel):
    """A product of the catalog. Prices are in cents to avoid floating point."""

    id: int
    name: str
    category: str
    price_cents: int


class ProductStore:
    """Starts with three products (ids 1 to 3)."""

    def __init__(self) -> None:
        self._products: dict[int, Product] = {}
        self._next_id = 1
        self.create(ProductRequest(name="Kettle", category="kitchen", price_cents=2999))
        self.create(ProductRequest(name="Toaster", category="kitchen", price_cents=3499))
        self.create(ProductRequest(name="Desk lamp", category="lighting", price_cents=1999))

    def all(self) -> list[Product]:
        """Every product, ordered by id."""
        return [self._products[product_id] for product_id in sorted(self._products)]

    def in_category(self, category: str) -> list[Product]:
        return [product for product in self.all() if product.category == category]

    def find(self, product_id: int) -> Product | None:
        return self._products.get(product_id)

    def create(self, request: ProductRequest) -> Product:
        product = Product(id=self._next_id, **request.model_dump())
        self._products[product.id] = product
        self._next_id += 1
        return product

    def replace(self, product_id: int, request: ProductRequest) -> Product | None:
        """Replaces every field of an existing product; None if there is no such product."""
        if product_id not in self._products:
            return None
        self._products[product_id] = Product(id=product_id, **request.model_dump())
        return self._products[product_id]

    def delete(self, product_id: int) -> bool:
        """True if a product was removed."""
        return self._products.pop(product_id, None) is not None
