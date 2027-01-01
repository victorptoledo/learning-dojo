from collections.abc import Callable

from orders.events import DomainEvent
from orders.ids import CustomerId, OrderId
from orders.money import Money
from orders.order import Order
from orders.order_repository import OrderRepository


class OrderService:
    """The application service: load, ask the aggregate, save, publish. No rules of its own."""

    def __init__(self, orders: OrderRepository, publish: Callable[[DomainEvent], None]) -> None:
        self._orders = orders
        self._publish = publish

    def create(self, order_id: str, customer_id: str, currency: str) -> OrderId:
        order = Order(OrderId(order_id), CustomerId(customer_id), currency)
        self._save(order)
        return order.id

    def add_line(self, order_id: OrderId, sku: str, quantity: int, unit_price: Money) -> None:
        order = self._load(order_id)
        order.add_line(sku, quantity, unit_price)
        self._save(order)

    def submit(self, order_id: OrderId) -> None:
        order = self._load(order_id)
        order.submit()
        self._save(order)

    def cancel(self, order_id: OrderId, reason: str) -> None:
        order = self._load(order_id)
        order.cancel(reason)
        self._save(order)

    def _load(self, order_id: OrderId) -> Order:
        order = self._orders.find(order_id)
        if order is None:
            raise ValueError(f"unknown order {order_id.value}")
        return order

    def _save(self, order: Order) -> None:
        self._orders.save(order)
        for event in order.pull_events():
            self._publish(event)
