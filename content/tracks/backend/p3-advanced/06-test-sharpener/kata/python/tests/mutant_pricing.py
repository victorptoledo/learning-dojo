"""The pricing rules with one bug, named by the environment variable PRICING_BUG."""

import os
from collections.abc import Sequence

from cart import Line, Tier

BUG = os.environ.get("PRICING_BUG")


def total(lines: Sequence[Line], coupon: str | None, tier: Tier) -> int:
    if not lines:
        if BUG == "empty-cart":
            return 499
        raise ValueError("empty cart")
    low = 0 if BUG == "quantity-zero" else 1
    high = 101 if BUG == "quantity-101" else 100
    bulk_from = 11 if BUG == "bulk-boundary" else 10
    subtotal = 0
    for line in lines:
        if not low <= line.quantity <= high:
            raise ValueError(f"quantity must be between 1 and 100: {line.sku}")
        line_total = line.unit_cents * line.quantity
        if line.quantity >= bulk_from:
            if BUG == "unit-rounding":
                line_total = line.unit_cents * 90 // 100 * line.quantity
            else:
                line_total = line_total * 90 // 100
        subtotal += line_total
    if BUG == "gold-before-coupon" and tier is Tier.GOLD:
        subtotal = subtotal * 95 // 100
    if coupon is not None:
        if coupon != "SAVE5":
            if BUG != "unknown-coupon":
                raise ValueError(f"unknown coupon: {coupon}")
        elif subtotal >= (5_001 if BUG == "coupon-boundary" else 5_000):
            subtotal -= 500
    if BUG != "gold-before-coupon" and tier is Tier.GOLD:
        subtotal = (subtotal * 95 + (50 if BUG == "gold-rounding" else 0)) // 100
    if subtotal < (3_001 if BUG == "shipping-boundary" else 3_000):
        subtotal += 499
    return subtotal
