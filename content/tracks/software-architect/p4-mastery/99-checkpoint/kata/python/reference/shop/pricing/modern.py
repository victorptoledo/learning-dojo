"""The new pricing rules: the same results as the legacy engine, one small rule per category."""

from shop.pricing.api import Category, PriceRequest

ECO_FEE_CENTS = 150
SMALL_ORDER_CENTS = 1000
HANDLING_CENTS = 300


class ModernPricing:
    def price_cents(self, request: PriceRequest) -> int:
        if request.quantity < 1 or request.unit_price_cents < 0:
            raise ValueError("bad line")
        base = request.unit_price_cents * request.quantity
        match request.category:
            case Category.BOOKS:
                return _books(base, request.quantity, request.member)
            case Category.ELECTRONICS:
                return _electronics(base, request.quantity)
            case Category.GROCERY:
                return _grocery(base, request.member)


def _books(base: int, quantity: int, member: bool) -> int:
    price = _percent(base, 95) if member else base
    return _percent(price, 90) if quantity >= 10 else price


def _electronics(base: int, quantity: int) -> int:
    price = _percent(base, 97) if quantity >= 3 else base
    return price + ECO_FEE_CENTS * quantity


def _grocery(base: int, member: bool) -> int:
    price = base + HANDLING_CENTS if base < SMALL_ORDER_CENTS else base
    return _percent(price, 90) if member else price


def _percent(cents: int, percent: int) -> int:
    """Rounds down at every step, as the invoices always have."""
    return cents * percent // 100
