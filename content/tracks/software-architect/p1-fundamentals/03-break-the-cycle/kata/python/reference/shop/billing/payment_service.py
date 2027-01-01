from shop.billing.invoice_service import InvoiceService
from shop.billing.payment_listener import PaymentListener


class PaymentService:
    """Records payments of invoices."""

    def __init__(self, invoices: InvoiceService, listener: PaymentListener) -> None:
        self._invoices = invoices
        self._listener = listener
        self._paid: set[str] = set()

    def record_payment(self, invoice_id: str, cents: int) -> None:
        invoice = self._invoices.find(invoice_id)
        if invoice is None:
            raise ValueError(f"unknown invoice {invoice_id}")
        if cents != invoice.total_cents:
            raise ValueError(f"amount does not match invoice {invoice_id}")
        if invoice_id in self._paid:
            raise RuntimeError(f"invoice already paid: {invoice_id}")
        self._paid.add(invoice_id)
        self._listener.invoice_paid(invoice.order_id)
