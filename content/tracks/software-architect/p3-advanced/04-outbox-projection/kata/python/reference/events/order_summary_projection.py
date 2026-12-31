from events.messages import CustomerSummary, Event, EventType


class OrderSummaryProjection:
    """A read model of open orders per customer, built from events, each applied once."""

    def __init__(self) -> None:
        self._applied: set[str] = set()
        self._summaries: dict[str, CustomerSummary] = {}

    def apply(self, event: Event) -> None:
        if event.id in self._applied:
            return
        self._applied.add(event.id)
        sign = 1 if event.type is EventType.ORDER_PLACED else -1
        old = self.summary(event.customer_id)
        self._summaries[event.customer_id] = CustomerSummary(
            event.customer_id,
            old.open_orders + sign,
            old.open_amount_cents + sign * event.amount_cents,
        )

    def summary(self, customer_id: str) -> CustomerSummary:
        return self._summaries.get(customer_id, CustomerSummary(customer_id))
