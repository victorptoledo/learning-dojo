"""Each test pins one rule at its boundary."""

import pytest
from cart import Line, Tier
from pricing import total


def test_a_small_order_pays_shipping():
    assert total([Line("mug", 1_000, 1)], None, Tier.STANDARD) == 1_499


@pytest.mark.parametrize(
    ("cents", "expected"),
    [
        pytest.param(2_999, 2_999 + 499, id="just below 3000"),
        pytest.param(3_000, 3_000, id="exactly 3000"),
    ],
)
def test_shipping_is_added_below_3000(cents, expected):
    assert total([Line("pen", cents, 1)], None, Tier.STANDARD) == expected


@pytest.mark.parametrize("quantity", [0, 101])
def test_quantities_outside_1_to_100_are_refused(quantity):
    with pytest.raises(ValueError, match="quantity"):
        total([Line("pen", 100, quantity)], None, Tier.STANDARD)


def test_a_quantity_of_100_is_fine():
    assert total([Line("pen", 100, 100)], None, Tier.STANDARD) == 9_000


def test_an_empty_cart_is_refused():
    with pytest.raises(ValueError, match="empty"):
        total([], None, Tier.STANDARD)


def test_ten_units_get_the_bulk_discount_and_nine_do_not():
    assert total([Line("mug", 1_000, 9)], None, Tier.STANDARD) == 9_000
    assert total([Line("mug", 1_000, 10)], None, Tier.STANDARD) == 9_000


def test_the_bulk_discount_rounds_the_line_and_not_each_unit():
    # 10 x 15 = 150, 10 % off = 135 (per unit it would be 13 x 10 = 130), plus shipping.
    assert total([Line("clip", 15, 10)], None, Tier.STANDARD) == 135 + 499


@pytest.mark.parametrize(("cents", "expected"), [(4_999, 4_999), (5_000, 4_500)])
def test_the_coupon_needs_a_subtotal_of_at_least_5000(cents, expected):
    assert total([Line("lamp", cents, 1)], "SAVE5", Tier.STANDARD) == expected


def test_unknown_coupons_are_refused():
    with pytest.raises(ValueError, match="FREE"):
        total([Line("lamp", 5_000, 1)], "FREE", Tier.STANDARD)


def test_gold_comes_after_the_coupon():
    # 5 200 - 500 = 4 700, then 5 % off = 4 465; gold first would give 4 940 and no coupon.
    assert total([Line("lamp", 5_200, 1)], "SAVE5", Tier.GOLD) == 4_465


def test_gold_rounds_down():
    # 3 010 x 0.95 = 2 859.5, so 2 859: below 3 000, and shipping is added.
    assert total([Line("lamp", 3_010, 1)], None, Tier.GOLD) == 2_859 + 499
