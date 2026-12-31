from collections.abc import Callable

from orders.order import Order
from orders.order_line import OrderLine
from orders.order_repository import OrderRepository


class OrderService:
    """Where the rules live today: some of them, in some methods."""

    def __init__(self, orders: OrderRepository, publish: Callable[[str], None]) -> None:
        self._orders = orders
        self._publish = publish

    def add_line(self, order_id: str, sku: str, quantity: int, unit_price_cents: int) -> None:
        order = self._load(order_id)
        if order.status != "DRAFT":
            raise RuntimeError(f"order is {order.status}")
        order.total_cents += quantity * unit_price_cents
        for line in order.lines:
            if line.sku == sku:
                line.quantity += quantity
                return
        order.lines.append(OrderLine(sku, quantity, unit_price_cents))

    def remove_line(self, order_id: str, sku: str) -> None:
        order = self._load(order_id)
        order.lines = [line for line in order.lines if line.sku != sku]

    def submit(self, order_id: str) -> None:
        order = self._load(order_id)
        order.status = "SUBMITTED"
        self._publish(f"submitted {order_id} for {order.customer.name}")

    def _load(self, order_id: str) -> Order:
        order = self._orders.find(order_id)
        if order is None:
            raise ValueError(f"unknown order {order_id}")
        return order
