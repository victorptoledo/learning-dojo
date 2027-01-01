"""The composition root: the one place that knows every implementation."""

from dataclasses import dataclass

from legacy.price_engine import PriceEngine
from shop.checkout import Checkout
from shop.pricing.legacy import LegacyPricing
from shop.pricing.modern import ModernPricing
from shop.pricing.strangler import StranglerPricing
from shop.reports import SalesReport


@dataclass(frozen=True)
class Shop:
    checkout: Checkout
    pricing: StranglerPricing
    report: SalesReport


def create() -> Shop:
    pricing = StranglerPricing(LegacyPricing(PriceEngine()), ModernPricing())
    return Shop(Checkout(pricing), pricing, SalesReport())
