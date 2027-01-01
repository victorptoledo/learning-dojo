from itertools import product

import pytest
from legacy.price_engine import PriceEngine
from shop.pricing.api import Category, PriceRequest
from shop.pricing.legacy import LegacyPricing
from shop.pricing.modern import ModernPricing

BOOKS, ELECTRONICS, GROCERY = Category.BOOKS, Category.ELECTRONICS, Category.GROCERY
CODES = {BOOKS: "BK", ELECTRONICS: "EL", GROCERY: "GR"}
UNITS = (0, 1, 7, 99, 333, 999, 1000, 1001, 4999, 12345)
QUANTITIES = (1, 2, 3, 4, 9, 10, 11, 25)


@pytest.mark.parametrize(
    "pricing", [LegacyPricing(PriceEngine()), ModernPricing()], ids=["legacy", "modern"]
)
@pytest.mark.parametrize("category", Category)
def test_every_price_agrees_with_the_engine_to_the_cent(pricing, category):
    for unit, quantity, member in product(UNITS, QUANTITIES, (False, True)):
        expected = PriceEngine().calc(CODES[category], unit, quantity, "M" if member else "G")
        request = PriceRequest(category, unit, quantity, member)
        assert pricing.price_cents(request) == expected, str(request)


@pytest.mark.parametrize(
    ("request_", "cents"),
    [
        (PriceRequest(BOOKS, 1000, 10, member=False), 9000),
        (PriceRequest(BOOKS, 950, 10, member=True), 8122),
        (PriceRequest(ELECTRONICS, 333, 3, member=False), 969 + 450),
        (PriceRequest(GROCERY, 999, 1, member=True), 1169),
        (PriceRequest(GROCERY, 1000, 1, member=False), 1000),
    ],
)
def test_some_known_prices(request_, cents):
    assert ModernPricing().price_cents(request_) == cents


@pytest.mark.parametrize(("unit", "quantity"), [(100, 0), (-1, 1)])
def test_the_modern_pricing_refuses_bad_lines_like_the_engine(unit, quantity):
    with pytest.raises(ValueError):
        ModernPricing().price_cents(PriceRequest(GROCERY, unit, quantity, member=False))
