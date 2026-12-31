"""The composition root: the one place that knows every implementation."""

from dataclasses import dataclass

from shop.checkout import Checkout
from shop.reports import SalesReport


@dataclass(frozen=True)
class Shop:
    checkout: Checkout
    report: SalesReport


def create() -> Shop:
    return Shop(Checkout(), SalesReport())
