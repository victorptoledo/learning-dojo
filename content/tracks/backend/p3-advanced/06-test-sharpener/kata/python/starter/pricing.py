"""Given and correct: the rules your tests must pin down. Do not change this file."""

from collections.abc import Sequence

from cart import Line, Tier


def total(lines: Sequence[Line], coupon: str | None, tier: Tier) -> int:
    """The amount to charge, in cents. See README.md for the rules."""
    if not lines:
        raise ValueError("empty cart")
    subtotal = 0
    for line in lines:
        if not 1 <= line.quantity <= 100:
            raise ValueError(f"quantity must be between 1 and 100: {line.sku}")
        line_total = line.unit_cents * line.quantity
        if line.quantity >= 10:
            line_total = line_total * 90 // 100
        subtotal += line_total
    if coupon is not None:
        if coupon != "SAVE5":
            raise ValueError(f"unknown coupon: {coupon}")
        if subtotal >= 5_000:
            subtotal -= 500
    if tier is Tier.GOLD:
        subtotal = subtotal * 95 // 100
    if subtotal < 3_000:
        subtotal += 499
    return subtotal
