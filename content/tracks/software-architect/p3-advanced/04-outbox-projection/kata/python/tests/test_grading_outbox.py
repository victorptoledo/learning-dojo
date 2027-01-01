import pytest
from events.database import Database
from events.messages import Event, EventType, OrderRow, OrderStatus, OutboxMessage
from events.order_service import OrderService
from events.outbox_relay import OutboxRelay


class FakeBroker:
    """A broker the test can take down."""

    def __init__(self) -> None:
        self.received: list[Event] = []
        self.fails_after: int | None = None

    def publish(self, event: Event) -> None:
        if len(self.received) == self.fails_after:
            raise ConnectionError("broker down")
        self.received.append(event)


@pytest.fixture
def db() -> Database:
    return Database()


@pytest.fixture
def broker() -> FakeBroker:
    return FakeBroker()


@pytest.fixture
def orders(db) -> OrderService:
    return OrderService(db)


@pytest.fixture
def relay(db, broker) -> OutboxRelay:
    return OutboxRelay(db, broker)


def placed(order: str, customer: str, cents: int) -> Event:
    return Event(f"evt-{order}-placed", EventType.ORDER_PLACED, order, customer, cents)


def test_a_placed_order_writes_the_row_and_the_message_together(db, orders):
    orders.place("o-1", "ada", 2500)
    assert db.orders() == {"o-1": OrderRow("o-1", "ada", 2500, OrderStatus.PLACED)}
    assert db.outbox() == [OutboxMessage(placed("o-1", "ada", 2500), sent=False)]


def test_refused_orders_write_nothing(db, orders, relay, broker):
    with pytest.raises(ValueError):
        orders.place("o-1", "ada", 0)
    assert db.orders() == {} and db.outbox() == []
    orders.place("o-2", "ada", 100)
    with pytest.raises(ValueError):
        orders.place("o-2", "bob", 100)
    assert relay.relay() == 1
    assert broker.received == [placed("o-2", "ada", 100)]


def test_cancelling_writes_the_status_and_the_message_together(db, orders):
    orders.place("o-1", "ada", 2500)
    orders.cancel("o-1")
    assert db.orders()["o-1"].status is OrderStatus.CANCELLED
    cancelled = Event("evt-o-1-cancelled", EventType.ORDER_CANCELLED, "o-1", "ada", 2500)
    assert db.outbox()[1:] == [OutboxMessage(cancelled)]
    with pytest.raises(RuntimeError):
        orders.cancel("o-1")
    with pytest.raises(ValueError):
        orders.cancel("o-9")
    assert len(db.outbox()) == 2


def test_the_relay_publishes_in_order_and_marks_messages_sent(db, orders, relay, broker):
    orders.place("o-1", "ada", 100)
    orders.place("o-2", "bob", 200)
    assert broker.received == []
    assert relay.relay() == 2
    assert broker.received == [placed("o-1", "ada", 100), placed("o-2", "bob", 200)]
    assert [message.sent for message in db.outbox()] == [True, True]
    assert relay.relay() == 0
    assert len(broker.received) == 2


def test_a_broker_that_fails_half_way_is_resumed_later(db, orders, relay, broker):
    for order in ("o-1", "o-2", "o-3"):
        orders.place(order, "ada", 100)
    broker.fails_after = 1
    assert relay.relay() == 1
    assert [message.sent for message in db.outbox()] == [True, False, False]
    broker.fails_after = None
    orders.place("o-4", "dee", 400)
    assert relay.relay() == 3
    assert [event.order_id for event in broker.received] == ["o-1", "o-2", "o-3", "o-4"]
