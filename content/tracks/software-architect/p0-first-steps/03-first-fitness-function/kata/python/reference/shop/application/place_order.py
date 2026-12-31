from shop.domain.order import Order
from shop.domain.price_converter import PriceConverter
from shop.infra.order_table import OrderRow, OrderTable


class PlaceOrder:
    """The use case: price an order in euros and store it."""

    def __init__(self, table: OrderTable, converter: PriceConverter) -> None:
        self._table = table
        self._converter = converter

    def place(self, order: Order) -> int:
        """Stores the order and returns its total in euro cents."""
        total = self._converter.to_euro_cents(order.total_cents, order.currency)
        self._table.insert(OrderRow(order.id, len(order.lines), total))
        return total
