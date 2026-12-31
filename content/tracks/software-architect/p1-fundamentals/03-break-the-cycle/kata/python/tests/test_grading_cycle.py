import inspect

from grading_graph import package_dependencies, scan
from shop.billing.invoice_request import InvoiceRequest
from shop.billing.invoice_service import InvoiceService
from shop.billing.payment_listener import PaymentListener
from shop.billing.payment_service import PaymentService

PACKAGES = package_dependencies(scan("shop"))


def test_structure_billing_uses_nothing_in_orders():
    assert "shop.billing" in PACKAGES, "the scan found no billing modules"
    assert "shop.orders" not in PACKAGES["shop.billing"], f"billing still uses orders: {PACKAGES}"


def test_orders_still_use_billing():
    assert "shop.billing" in PACKAGES["shop.orders"], "keep the direction orders -> billing"


def test_structure_no_package_reaches_itself():
    for start in PACKAGES:
        seen: set[str] = set()
        todo = list(PACKAGES[start])
        while todo:
            following = todo.pop()
            assert following != start, f"package cycle through {start}: {PACKAGES}"
            if following not in seen:
                seen.add(following)
                todo.extend(PACKAGES.get(following, ()))


def test_the_payment_listener_is_a_port_of_billing():
    is_protocol = getattr(PaymentListener, "_is_protocol", False)
    assert is_protocol or inspect.isabstract(PaymentListener)
    assert callable(PaymentListener.invoice_paid)


def test_billing_works_with_any_listener():
    class Told(list):
        def invoice_paid(self, order_id: str) -> None:
            self.append(order_id)

    invoices, told = InvoiceService(), Told()
    payments = PaymentService(invoices, told)
    invoices.invoice(InvoiceRequest("o-9", "bob", 1000))
    payments.record_payment("INV-1", 1200)
    assert told == ["o-9"]
