import pricing_steps
from outbox import AuditLog, SalesTeamMail
from quote import Quote
from quote_engine import QuoteEngine
from quote_request import QuoteRequest


class QuoteService:
    """The old API, kept for its callers: builds a request and wires the audit log and the
    sales mail as listeners."""

    def __init__(self, audit: AuditLog, mail: SalesTeamMail) -> None:
        self._engine = QuoteEngine(pricing_steps.standard())

        def record(request: QuoteRequest, quote: Quote) -> None:
            audit.record(f"{request.customer} {request.product} x{request.quantity} = {quote.cents}")

        def tell_sales(request: QuoteRequest, quote: Quote) -> None:
            if quote.cents > 100_000:
                mail.send(f"Big quote for {request.customer}: {quote.cents}")

        self._engine.subscribe(record)
        self._engine.subscribe(tell_sales)

    def quote(self, customer: str, product: str, quantity: int, unit_cents: int,
              vip: bool, coupon: str | None, express: bool) -> Quote:
        return self._engine.quote(QuoteRequest(
            customer=customer, product=product, quantity=quantity, unit_cents=unit_cents,
            vip=vip, coupon=coupon, express=express,
        ))
