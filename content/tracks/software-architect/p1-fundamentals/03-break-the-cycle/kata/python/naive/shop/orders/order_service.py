from collections.abc import Iterable

from shop.billing.invoice_request import InvoiceRequest
from shop.billing.invoice_service import InvoiceService
from shop.orders.order import Order, OrderLine
from shop.orders.order_repository import OrderRepository


class OrderService:
    """Places orders and has them invoiced."""

    def __init__(self, orders: OrderRepository, invoices: InvoiceService) -> None:
        self._orders = orders
        self._invoices = invoices

    def place(self, order_id: str, customer: str, lines: Iterable[OrderLine]) -> Order:
        if self._orders.find(order_id) is not None:
            raise ValueError(f"duplicate order {order_id}")
        order = Order(order_id, customer, lines)
        self._orders.save(order)
        net = sum(line.quantity * line.unit_price_cents for line in order.lines)
        invoice = self._invoices.invoice(InvoiceRequest(order.id, order.customer, net))
        order.mark_invoiced(invoice.id)
        return order
