from shop.app import create
from shop.billing.invoice import Invoice
from shop.orders.order import OrderLine, OrderStatus


def test_an_order_is_invoiced_and_then_paid():
    shop = create()
    order = shop.orders.place("o-1", "ada", [OrderLine("book", 2, 1000)])
    assert order.invoice_id == "INV-1"
    assert shop.invoices.find("INV-1") == Invoice("INV-1", "o-1", "ada", 2000, 400)
    assert order.status is OrderStatus.INVOICED
    shop.payments.record_payment("INV-1", 2400)
    assert order.status is OrderStatus.PAID
