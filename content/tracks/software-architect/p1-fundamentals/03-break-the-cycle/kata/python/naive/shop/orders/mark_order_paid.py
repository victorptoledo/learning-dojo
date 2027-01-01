from shop.orders.order_repository import OrderRepository


class MarkOrderPaid:
    """Orders' side of the port: a paid invoice marks its order paid."""

    def __init__(self, orders: OrderRepository) -> None:
        self._orders = orders

    def invoice_paid(self, order_id: str) -> None:
        order = self._orders.find(order_id)
        if order is None:
            raise ValueError(f"unknown order {order_id}")
        order.mark_paid()
