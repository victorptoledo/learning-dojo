from legacy.price_engine import PriceEngine
from shop.pricing.api import Category, PriceRequest

_CODES = {Category.BOOKS: "BK", Category.ELECTRONICS: "EL", Category.GROCERY: "GR"}


class LegacyPricing:
    """The adapter that keeps the legacy engine's strings out of the rest of the shop."""

    def __init__(self, engine: PriceEngine) -> None:
        self._engine = engine

    def price_cents(self, request: PriceRequest) -> int:
        customer = "M" if request.member else "G"
        return self._engine.calc(
            _CODES[request.category], request.unit_price_cents, request.quantity, customer
        )
