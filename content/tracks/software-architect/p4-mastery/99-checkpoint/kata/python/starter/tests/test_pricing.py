import pytest
from legacy.price_engine import PriceEngine
from shop.pricing.api import Category, PriceRequest
from shop.pricing.legacy import LegacyPricing
from shop.pricing.modern import ModernPricing
from shop.pricing.strangler import Mode, StranglerPricing


class OneCent:
    """A wrong implementation of the port."""

    def price_cents(self, request: PriceRequest) -> int:
        return 1


@pytest.mark.parametrize("quantity", [1, 3, 10])
@pytest.mark.parametrize("category", Category)
def test_modern_agrees_with_legacy_on_a_few_lines(category, quantity):
    request = PriceRequest(category, 333, quantity, member=True)
    expected = LegacyPricing(PriceEngine()).price_cents(request)
    assert ModernPricing().price_cents(request) == expected


def test_a_shadow_run_answers_with_legacy_and_logs_differences():
    pricing = StranglerPricing(LegacyPricing(PriceEngine()), OneCent())
    pricing.route(Category.BOOKS, Mode.SHADOW)
    assert pricing.price_cents(PriceRequest(Category.BOOKS, 1000, 1, member=False)) == 1000
    assert [mismatch.legacy_cents for mismatch in pricing.mismatches] == [1000]
