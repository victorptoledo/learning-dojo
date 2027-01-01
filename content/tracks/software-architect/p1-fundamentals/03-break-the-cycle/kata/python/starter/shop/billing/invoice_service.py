from shop.billing.invoice import Invoice
from shop.orders.order import Order


class InvoiceService:
    """Writes and keeps invoices."""

    def __init__(self) -> None:
        self._invoices: list[Invoice] = []

    def invoice_for(self, order: Order) -> Invoice:
        net = sum(line.quantity * line.unit_price_cents for line in order.lines)
        vat = (net * 20 + 50) // 100
        invoice = Invoice(f"INV-{len(self._invoices) + 1}", order.id, order.customer, net, vat)
        self._invoices.append(invoice)
        return invoice

    def find(self, invoice_id: str) -> Invoice | None:
        return next((invoice for invoice in self._invoices if invoice.id == invoice_id), None)

    def all(self) -> list[Invoice]:
        return list(self._invoices)
