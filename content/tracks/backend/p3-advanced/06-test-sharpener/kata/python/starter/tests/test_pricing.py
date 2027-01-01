"""Your tests. Import `total` from `pricing`."""

from cart import Line, Tier
from pricing import total


def test_a_small_order_pays_shipping():
    assert total([Line("mug", 1_000, 1)], None, Tier.STANDARD) == 1_499
