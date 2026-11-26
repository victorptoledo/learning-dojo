from outbox import AuditLog, SalesTeamMail
from quote import Quote


class QuoteService:
    """Prices quotes. Seven positional parameters (two of them booleans that are easy to swap),
    the pricing rules in one method in a fixed order, and the audit log and the sales mail
    called directly at the end: a new rule or a new party interested in quotes means editing
    this class."""

    def __init__(self, audit: AuditLog, mail: SalesTeamMail) -> None:
        self.audit = audit
        self.mail = mail

    def quote(self, customer: str, product: str, quantity: int, unit_cents: int,
              vip: bool, coupon: str | None, express: bool) -> Quote:
        if not customer or not customer.strip():
            raise ValueError("customer is required")
        if not product or not product.strip():
            raise ValueError("product is required")
        if quantity < 1:
            raise ValueError("quantity must be at least 1")
        if unit_cents < 0:
            raise ValueError("unit price cannot be negative")

        cents = quantity * unit_cents
        adjustments = []
        if quantity >= 10:
            cents -= cents * 5 // 100
            adjustments.append("bulk -5%")
        if vip:
            cents -= cents * 10 // 100
            adjustments.append("vip -10%")
        if coupon == "SAVE5":
            cents = max(0, cents - 500)
            adjustments.append("coupon SAVE5")
        if express:
            cents += 1500
            adjustments.append("express +15.00")
        cents += (cents * 23 + 50) // 100
        adjustments.append("tax 23%")

        quote = Quote(customer, cents, tuple(adjustments))
        self.audit.record(f"{customer} {product} x{quantity} = {cents}")
        if cents > 100_000:
            self.mail.send(f"Big quote for {customer}: {cents}")
        return quote
