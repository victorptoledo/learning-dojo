from orders.ids import OrderId
from orders.order import Order


class OrderRepository:
    """One repository per aggregate, keyed by the root's identity."""

    def __init__(self) -> None:
        self._orders: dict[OrderId, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.id] = order

    def find(self, order_id: OrderId) -> Order | None:
        return self._orders.get(order_id)
