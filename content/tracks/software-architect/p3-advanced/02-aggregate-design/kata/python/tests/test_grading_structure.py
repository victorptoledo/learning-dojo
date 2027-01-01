import pytest
from orders.ids import CustomerId, OrderId
from orders.money import Money
from orders.order import Order
from orders.order_line import OrderLine


def new_order() -> Order:
    order = Order(OrderId("o-1"), CustomerId("c-1"), "EUR")
    order.add_line("pen", 1, Money(100, "EUR"))
    return order


@pytest.mark.parametrize("name", ["id", "customer_id", "currency", "status", "lines", "total"])
def test_structure_nothing_public_can_be_assigned(name):
    order = new_order()
    with pytest.raises(AttributeError):
        setattr(order, name, getattr(order, name))


def test_structure_lines_cannot_be_used_to_change_the_order():
    order = new_order()
    lines = order.lines
    if hasattr(lines, "append"):
        lines.append(OrderLine("free", 1, Money(0, "EUR")))
    assert [line.sku for line in order.lines] == ["pen"]


def test_value_objects_validate_themselves():
    for make in (
        lambda: Money(-1, "EUR"),
        lambda: Money(1, "EURO"),
        lambda: Money(1, "eur"),
        lambda: OrderId(" "),
        lambda: CustomerId(""),
        lambda: Money(1, "EUR") + Money(1, "USD"),
        lambda: Order(OrderId("o-1"), CustomerId("c-1"), "euros"),
    ):
        with pytest.raises(ValueError):
            make()


def test_value_objects_are_equal_by_value():
    assert Money(3, "EUR") + Money(4, "EUR") == Money(7, "EUR")
    assert Money(3, "EUR") * 4 == Money(12, "EUR")
    assert Money.zero("BRL") == Money(0, "BRL")
    assert {OrderId("a"), OrderId("a")} == {OrderId("a")}
