from events.messages import CustomerSummary, Event


class OrderSummaryProjection:
    """A read model of open orders per customer, built from events, each applied once."""

    def __init__(self) -> None:
        self._applied: set[str] = set()
        self._summaries: dict[str, CustomerSummary] = {}

    def apply(self, event: Event) -> None:
        raise NotImplementedError("todo apply the event once")

    def summary(self, customer_id: str) -> CustomerSummary:
        raise NotImplementedError("todo read the summary")
