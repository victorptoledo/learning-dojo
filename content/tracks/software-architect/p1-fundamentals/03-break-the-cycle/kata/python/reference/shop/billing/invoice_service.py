from shop.billing.invoice import Invoice
from shop.billing.invoice_request import InvoiceRequest


class InvoiceService:
    """Writes and keeps invoices."""

    def __init__(self) -> None:
        self._invoices: list[Invoice] = []

    def invoice(self, request: InvoiceRequest) -> Invoice:
        number = len(self._invoices) + 1
        vat = (request.net_cents * 20 + 50) // 100
        invoice = Invoice(
            f"INV-{number}", request.order_id, request.customer, request.net_cents, vat
        )
        self._invoices.append(invoice)
        return invoice

    def find(self, invoice_id: str) -> Invoice | None:
        return next((invoice for invoice in self._invoices if invoice.id == invoice_id), None)

    def all(self) -> list[Invoice]:
        return list(self._invoices)
