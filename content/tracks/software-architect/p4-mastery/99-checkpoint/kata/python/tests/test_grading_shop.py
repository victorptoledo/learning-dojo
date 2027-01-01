from legacy.price_engine import PriceEngine
from shop.app import create
from shop.checkout import CartLine, Checkout
from shop.pricing.api import Category, PriceRequest
from shop.pricing.strangler import Mode

BOOKS, ELECTRONICS, GROCERY = Category.BOOKS, Category.ELECTRONICS, Category.GROCERY
CART = [
    CartLine("dune", BOOKS, 1299, 10),
    CartLine("cable", ELECTRONICS, 899, 3),
    CartLine("tea", GROCERY, 450, 2),
]


def legacy_total(customer: str) -> int:
    lines = (("BK", 1299, 10), ("EL", 899, 3), ("GR", 450, 2))
    return sum(PriceEngine().calc(*line, customer) for line in lines)


class TenCents:
    def __init__(self) -> None:
        self.asked: list[PriceRequest] = []

    def price_cents(self, request: PriceRequest) -> int:
        self.asked.append(request)
        return 10


def test_checkout_asks_the_port_once_per_line_with_the_customer_type():
    pricing = TenCents()
    checkout = Checkout(pricing)
    assert checkout.total_cents(CART, member=True) == 30
    assert pricing.asked == [
        PriceRequest(BOOKS, 1299, 10, member=True),
        PriceRequest(ELECTRONICS, 899, 3, member=True),
        PriceRequest(GROCERY, 450, 2, member=True),
    ]
    assert checkout.total_cents([], member=False) == 0, "an empty cart costs nothing"


def test_the_shop_prices_exactly_as_before_on_legacy():
    shop = create()
    assert {shop.pricing.mode(category) for category in Category} == {Mode.LEGACY}
    assert shop.checkout.total_cents(CART, member=False) == legacy_total("G")
    assert shop.checkout.total_cents(CART, member=True) == legacy_total("M")


def test_the_shop_migrates_every_category_through_a_clean_shadow_run():
    shop = create()
    for category in Category:
        shop.pricing.route(category, Mode.SHADOW)
    for member in (True, False, True):
        shop.checkout.total_cents(CART, member)
    assert shop.pricing.mismatches == [], "the modern pricing agrees with the engine"
    for category in Category:
        shop.pricing.route(category, Mode.MODERN)
    assert shop.checkout.total_cents(CART, member=True) == legacy_total("M")


def test_the_report_still_works():
    assert create().report.guest_price_cents("GR", 450, 2) == 1200
