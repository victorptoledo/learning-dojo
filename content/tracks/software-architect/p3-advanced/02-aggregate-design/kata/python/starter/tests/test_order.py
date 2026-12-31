import pytest
from orders.events import OrderSubmitted
from orders.ids import CustomerId, OrderId
from orders.money import Money
from orders.order import Order


def test_a_submitted_order_records_an_event_and_accepts_no_more_lines():
    order = Order(OrderId("o-1"), CustomerId("c-1"), "EUR")
    order.add_line("pen", 2, Money(150, "EUR"))
    order.add_line("pen", 1, Money(150, "EUR"))
    order.submit()
    assert order.total == Money(450, "EUR")
    assert order.pull_events() == [
        OrderSubmitted(OrderId("o-1"), CustomerId("c-1"), Money(450, "EUR"))
    ]
    with pytest.raises(RuntimeError):
        order.add_line("ink", 1, Money(400, "EUR"))
