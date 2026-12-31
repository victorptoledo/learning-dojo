from shop.app import place_order
from shop.domain.order import Order, OrderLine
from shop.infra.order_table import OrderRow, OrderTable


def test_an_order_in_dollars_is_stored_in_euros():
    table = OrderTable()
    order = Order("o-1", "USD", (OrderLine("book", 2, 1000),))
    assert place_order(table).place(order) == 1840
    assert table.all() == [OrderRow("o-1", 1, 1840)]
