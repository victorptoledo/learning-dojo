"""Characterisation tests: they pin today's behaviour, so they pass before and after the
refactoring. Keep them green while you move the code."""

import pytest
from errors import IllegalTransition
from order import Order


def test_the_happy_path_goes_from_created_to_delivered():
    order = Order("o-1", 1250)
    assert order.describe() == "o-1: created"
    order.pay()
    assert order.describe() == "o-1: paid 12.50"
    order.ship("TRK-9")
    assert order.status == "SHIPPED"
    order.deliver()
    assert order.describe() == "o-1: delivered with TRK-9"


def test_cancelling_a_paid_order_refunds_it():
    order = Order("o-2", 990)
    order.pay()
    order.cancel("changed my mind")
    assert order.describe() == "o-2: cancelled (changed my mind), refunded 9.90"


def test_illegal_transitions_are_refused():
    order = Order("o-3", 100)
    with pytest.raises(IllegalTransition, match="^cannot ship an order that is created$"):
        order.ship("TRK")
