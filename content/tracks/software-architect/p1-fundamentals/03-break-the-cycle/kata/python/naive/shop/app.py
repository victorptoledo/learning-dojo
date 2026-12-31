"""The composition root."""

from dataclasses import dataclass

from shop.billing.invoice_service import InvoiceService
from shop.billing.payment_service import PaymentService
from shop.orders.mark_order_paid import MarkOrderPaid
from shop.orders.order_repository import OrderRepository
from shop.orders.order_service import OrderService


@dataclass(frozen=True)
class Shop:
    """The wired shop. Do not change it."""

    orders: OrderService
    payments: PaymentService
    order_repository: OrderRepository
    invoices: InvoiceService


def create() -> Shop:
    order_repository = OrderRepository()
    invoices = InvoiceService()
    payments = PaymentService(invoices, MarkOrderPaid(order_repository))
    return Shop(OrderService(order_repository, invoices), payments, order_repository, invoices)
