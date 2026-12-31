from decimal import Decimal

from fuel import Refill


def test_the_cost_of_a_refill():
    assert Refill("Repsol", 2, "1.50").cost == Decimal("3.00")
