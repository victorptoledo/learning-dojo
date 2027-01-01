import pytest
from shop.app import create
from shop.billing.invoice import Invoice
from shop.billing.invoice_request import InvoiceRequest
from shop.billing.invoice_service import InvoiceService
from shop.orders.order import OrderLine, OrderStatus

PEN = OrderLine("pen", 1, 500)


def test_invoices_are_numbered_and_taxed_half_up():
    invoices = InvoiceService()
    assert invoices.invoice(InvoiceRequest("a", "x", 1002)) == Invoice("INV-1", "a", "x", 1002, 200)
    assert invoices.invoice(InvoiceRequest("b", "y", 1003)) == Invoice("INV-2", "b", "y", 1003, 201)
    assert invoices.invoice(InvoiceRequest("c", "z", 1)) == Invoice("INV-3", "c", "z", 1, 0)
    assert len(invoices.all()) == 3


def test_placing_an_order_invoices_the_sum_of_its_lines():
    shop = create()
    order = shop.orders.place("o-1", "ada", [OrderLine("pen", 3, 150), OrderLine("ink", 2, 275)])
    assert (order.status, order.invoice_id) == (OrderStatus.INVOICED, "INV-1")
    assert shop.invoices.find("INV-1") == Invoice("INV-1", "o-1", "ada", 1000, 200)


def test_a_full_payment_marks_its_own_order_paid():
    shop = create()
    first = shop.orders.place("o-1", "ada", [PEN])
    second = shop.orders.place("o-2", "bob", [OrderLine("map", 1, 800)])
    shop.payments.record_payment("INV-2", 960)
    assert first.status is OrderStatus.INVOICED
    assert second.status is OrderStatus.PAID
    assert shop.order_repository.find("o-2") is second


def test_a_wrong_amount_is_rejected_and_changes_nothing():
    shop = create()
    order = shop.orders.place("o-1", "ada", [PEN])
    with pytest.raises(ValueError):
        shop.payments.record_payment("INV-1", 500)
    assert order.status is OrderStatus.INVOICED
    shop.payments.record_payment("INV-1", 600)
    assert order.status is OrderStatus.PAID


def test_unknown_and_repeated_payments_are_rejected():
    shop = create()
    shop.orders.place("o-1", "ada", [PEN])
    with pytest.raises(ValueError):
        shop.payments.record_payment("INV-9", 600)
    shop.payments.record_payment("INV-1", 600)
    with pytest.raises(RuntimeError):
        shop.payments.record_payment("INV-1", 600)


def test_a_duplicate_order_is_rejected_before_invoicing():
    shop = create()
    shop.orders.place("o-1", "ada", [PEN])
    with pytest.raises(ValueError):
        shop.orders.place("o-1", "ada", [PEN])
    assert len(shop.invoices.all()) == 1
