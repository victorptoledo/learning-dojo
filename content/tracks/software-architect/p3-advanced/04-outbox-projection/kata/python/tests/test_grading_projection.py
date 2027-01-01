import pytest
from events.database import Database
from events.messages import CustomerSummary, Event, EventType
from events.order_service import OrderService
from events.order_summary_projection import OrderSummaryProjection
from events.outbox_relay import OutboxRelay


@pytest.fixture
def projection() -> OrderSummaryProjection:
    return OrderSummaryProjection()


PLACED, CANCELLED = EventType.ORDER_PLACED, EventType.ORDER_CANCELLED


def test_an_unknown_customer_has_nothing_open(projection):
    assert projection.summary("nobody") == CustomerSummary("nobody", 0, 0)


def test_placed_and_cancelled_orders_are_counted(projection):
    projection.apply(Event("e1", PLACED, "o-1", "ada", 100))
    projection.apply(Event("e2", PLACED, "o-2", "ada", 250))
    projection.apply(Event("e3", PLACED, "o-3", "bob", 900))
    projection.apply(Event("e4", CANCELLED, "o-1", "ada", 100))
    assert projection.summary("ada") == CustomerSummary("ada", 1, 250)
    assert projection.summary("bob") == CustomerSummary("bob", 1, 900)


def test_a_redelivered_event_is_applied_once(projection):
    placed = Event("e1", PLACED, "o-1", "ada", 100)
    cancelled = Event("e2", CANCELLED, "o-1", "ada", 100)
    projection.apply(placed)
    projection.apply(placed)
    assert projection.summary("ada") == CustomerSummary("ada", 1, 100)
    for event in (cancelled, cancelled, placed):
        projection.apply(event)
    assert projection.summary("ada") == CustomerSummary("ada", 0, 0)


def test_the_read_model_survives_a_broker_that_redelivers_everything(projection):
    class RedeliveringBroker:
        def publish(self, event: Event) -> None:
            projection.apply(event)
            projection.apply(event)

    db = Database()
    orders, relay = OrderService(db), OutboxRelay(db, RedeliveringBroker())
    orders.place("o-1", "ada", 100)
    orders.place("o-2", "ada", 200)
    relay.relay()
    orders.cancel("o-2")
    relay.relay()
    assert projection.summary("ada") == CustomerSummary("ada", 1, 100)
