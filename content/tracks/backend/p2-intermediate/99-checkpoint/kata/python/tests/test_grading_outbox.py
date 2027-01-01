import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

import pytest
from api import create_app
from broker import FakeBroker
from database import Database
from fastapi.testclient import TestClient
from order_service import OrderService
from orders import MAX_ATTEMPTS, RelayResult
from outbox_relay import OutboxRelay
from shipping_consumer import ShippingConsumer

NOW = datetime(2026, 11, 14, 10, tzinfo=UTC)


class System:
    """An empty database and broker, and everything that uses them."""

    def __init__(self):
        self.db = Database()
        self.broker = FakeBroker()
        self.relay = OutboxRelay(self.db, self.broker, lambda: NOW)
        self.shipping = ShippingConsumer(self.db)
        self.client = TestClient(create_app(OrderService(self.db)), raise_server_exceptions=False)

    def post(self, customer, cents):
        return self.client.post("/orders", json={"customer": customer, "totalCents": cents})

    def place(self, customer, cents=100):
        response = self.post(customer, cents)
        assert response.status_code == 201, response.text
        return response.json()["id"]

    def read(self):
        with self.db.transaction() as tables:
            return tables

    def order_ids(self):
        return [json.loads(message.payload)["orderId"] for message in self.broker.published]


@pytest.fixture
def system():
    return System()


def test_placing_an_order_writes_an_outbox_event_and_publishes_nothing_yet(system):
    id = system.place("ada", 500)
    [event] = system.read().events()
    assert event.type == "OrderPlaced"
    assert event.payload == f'{{"orderId":{id},"customer":"ada","totalCents":500}}'
    assert event.published_at is None
    assert system.broker.published == [], "publishing is the relay's job, after the commit"


def test_the_payload_is_valid_json_for_any_customer(system):
    system.place('Ada "the first"')
    [event] = system.read().events()
    assert json.loads(event.payload)["customer"] == 'Ada "the first"'


def test_a_failed_order_leaves_neither_the_order_nor_its_event(system):
    refused = system.post("blocked", 100)
    assert refused.status_code == 422
    assert refused.json()["detail"] == "orders from blocked are refused"
    assert (system.read().orders(), system.read().events()) == ([], [])


def test_orders_are_validated(system):
    assert system.post(" ", 100).status_code == 400
    assert system.post("ada", 0).status_code == 400
    assert system.read().orders() == []


def test_the_relay_publishes_pending_events_in_order_and_marks_them(system):
    ids = [system.place(customer) for customer in "abc"]
    assert system.relay.publish_pending(2) == RelayResult(2, False)
    assert system.relay.publish_pending(10) == RelayResult(1, False)
    assert system.relay.publish_pending(10) == RelayResult(0, False)
    assert system.order_ids() == ids
    events = system.read().events()
    assert [event.published_at for event in events] == [NOW] * 3
    assert [m.event_id for m in system.broker.published] == [e.event_id for e in events]


def test_a_broker_failure_stops_the_run_keeps_the_order_and_retries_later(system):
    ids = [system.place("x"), system.place("y")]
    system.broker.failures_left = 1
    assert system.relay.publish_pending(10) == RelayResult(0, True)
    assert system.read().events()[0].attempts == 1
    assert system.broker.published == [], "the second event must not overtake the first"
    assert system.relay.publish_pending(10) == RelayResult(2, False)
    assert system.order_ids() == ids


def test_an_event_that_keeps_failing_is_parked_as_dead(system):
    _, next_id = system.place("poison"), system.place("next")
    system.broker.failures_left = MAX_ATTEMPTS
    for _ in range(MAX_ATTEMPTS):
        assert system.relay.publish_pending(10).failed
    assert system.read().events()[0].is_dead
    assert system.relay.publish_pending(10) == RelayResult(1, False)
    assert system.order_ids() == [next_id], "the queue moves on past the dead event"


def test_the_consumer_ships_each_order_once_even_if_the_event_comes_twice(system):
    id = system.place("dup")
    system.relay.publish_pending(10)
    [message] = system.broker.published
    arguments = (message.event_id, message.type, message.payload)
    assert system.shipping.handle(*arguments) is True
    assert system.shipping.handle(*arguments) is False
    assert system.read().shipments() == [id]


def test_other_events_are_ignored_and_a_bad_payload_is_not_marked_as_processed(system):
    assert system.shipping.handle("e-1", "OrderCancelled", '{"orderId":7}') is False
    with pytest.raises(Exception):  # noqa: B017
        system.shipping.handle("e-1", "OrderPlaced", "{}")
    assert system.read().shipments() == []
    assert system.shipping.handle("e-1", "OrderPlaced", '{"orderId":7}') is True
    assert system.read().shipments() == [7]


def test_concurrent_duplicate_deliveries_still_ship_once(system):
    def deliver(_):
        return system.shipping.handle("e-race", "OrderPlaced", '{"orderId":9}')

    with ThreadPoolExecutor(8) as threads:
        processed = list(threads.map(deliver, range(40)))
    assert processed.count(True) == 1
    assert system.read().shipments() == [9]
