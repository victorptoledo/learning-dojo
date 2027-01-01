from events.database import Database
from events.messages import CustomerSummary, Event
from events.order_service import OrderService
from events.order_summary_projection import OrderSummaryProjection
from events.outbox_relay import OutboxRelay


class ForwardingBroker:
    """Hands every event straight to a projection."""

    def __init__(self, projection: OrderSummaryProjection) -> None:
        self.published: list[Event] = []
        self._projection = projection

    def publish(self, event: Event) -> None:
        self.published.append(event)
        self._projection.apply(event)


def test_a_placed_order_reaches_the_read_model_through_the_relay():
    db, projection = Database(), OrderSummaryProjection()
    broker = ForwardingBroker(projection)
    OrderService(db).place("o-1", "ada", 2500)
    assert broker.published == []
    assert OutboxRelay(db, broker).relay() == 1
    assert projection.summary("ada") == CustomerSummary("ada", 1, 2500)
