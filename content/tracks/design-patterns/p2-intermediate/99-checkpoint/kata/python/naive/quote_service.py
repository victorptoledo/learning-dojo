import pricing_steps
from outbox import AuditLog, SalesTeamMail
from quote import Quote
from quote_engine import QuoteEngine
from quote_request import QuoteRequest


class QuoteService:
    """Naive: wires the audit log straight into the engine."""

    def __init__(self, audit: AuditLog, mail: SalesTeamMail) -> None:
        self._engine = QuoteEngine(pricing_steps.standard(), audit)

        def tell_sales(request: QuoteRequest, quote: Quote) -> None:
            if quote.cents > 100_000:
                mail.send(f"Big quote for {request.customer}: {quote.cents}")

        self._engine.subscribe(tell_sales)

    def quote(self, customer: str, product: str, quantity: int, unit_cents: int,
              vip: bool, coupon: str | None, express: bool) -> Quote:
        return self._engine.quote(QuoteRequest(
            customer=customer, product=product, quantity=quantity, unit_cents=unit_cents,
            vip=vip, coupon=coupon, express=express,
        ))
