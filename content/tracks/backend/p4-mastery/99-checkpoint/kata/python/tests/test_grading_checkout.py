import pytest
from api import create_app
from checkout_saga import CheckoutSaga
from fastapi.testclient import TestClient
from flags import SAGA_CHECKOUT, FlagStore
from legacy_checkout import LegacyCheckout
from models import CheckoutRequest, OrderStatus
from order_backfill import OrderBackfill
from orders import Orders
from rollout import Rollout
from sagas import Saga, SagaStep, SagaStore
from services import Crash, FakeInventory, FakePayments, FakeShipping


class Shop:
    """Empty tables, fresh fake services and the flag off."""

    def __init__(self) -> None:
        self.orders = Orders()
        self.sagas = SagaStore()
        self.inventory = FakeInventory()
        self.payments = FakePayments()
        self.shipping = FakeShipping()
        self.flags = FlagStore()
        self.rollout = Rollout(self.flags)
        self.saga = CheckoutSaga(
            self.orders, self.sagas, self.inventory, self.payments, self.shipping
        )
        self.legacy = LegacyCheckout(self.orders)
        self.backfill = OrderBackfill(self.orders)
        app = create_app(self.rollout, self.saga, self.legacy, self.orders)
        self.client = TestClient(app, raise_server_exceptions=False)

    def only_saga(self) -> Saga:
        sagas = self.sagas.all()
        assert len(sagas) == 1, "one saga for each checkout"
        return sagas[0]

    def old_row(self, customer_name: str, customer: str | None = None) -> int:
        return self.orders.add(checkout(), customer_name, customer, OrderStatus.CONFIRMED)


@pytest.fixture
def shop() -> Shop:
    return Shop()


def checkout(sku="BOOK", quantity=1, address="1 Main St") -> CheckoutRequest:
    return CheckoutRequest(
        customer_name="Ada Lovelace",
        sku=sku,
        quantity=quantity,
        total_cents=2500 * quantity,
        address=address,
    )


# The saga


def test_a_checkout_reserves_charges_ships_and_confirms(shop):
    result = shop.saga.start(checkout(quantity=3))
    assert (result.status, result.reason, result.path) == ("CONFIRMED", None, "saga")
    saga = shop.only_saga()
    assert (saga.step, saga.order_id) == (SagaStep.DONE, result.order_id)
    assert shop.inventory.stock["BOOK"] == 97
    assert shop.payments.captured_cents == 7500
    assert shop.shipping.scheduled == {saga.id: "1 Main St"}, "the key is the id of the saga"
    order = shop.orders.find(result.order_id)
    assert order.status == "CONFIRMED"
    assert (order.customer_name, order.customer) == ("Ada Lovelace", "Ada Lovelace")


def test_out_of_stock_cancels_without_charging(shop):
    result = shop.saga.start(checkout("LAMP", 3))
    assert (result.status, result.reason) == ("CANCELLED", "out of stock")
    assert shop.payments.calls == 0
    assert shop.inventory.stock["LAMP"] == 2
    assert shop.only_saga().step is SagaStep.COMPENSATED
    assert shop.orders.find(result.order_id).reason == "out of stock"


def test_a_declined_card_releases_the_stock(shop):
    shop.payments.decline_next = True
    result = shop.saga.start(checkout("LAMP", 2))
    assert (result.status, result.reason) == ("CANCELLED", "card declined")
    assert shop.inventory.stock["LAMP"] == 2
    assert shop.inventory.reservations == {}
    assert shop.payments.captured_cents == 0
    assert shop.orders.find(result.order_id).status == "CANCELLED"


def test_an_undeliverable_address_refunds_and_releases(shop):
    result = shop.saga.start(checkout(address="7 Coral Way, Atlantis"))
    assert (result.status, result.reason) == ("CANCELLED", "undeliverable")
    saga = shop.only_saga()
    assert shop.payments.refunded == {saga.id}
    assert shop.inventory.stock["BOOK"] == 100
    assert shop.shipping.scheduled == {}
    assert saga.failed_at is SagaStep.SHIPPING


def test_a_crash_after_the_charge_resumes_without_charging_twice(shop):
    shop.payments.crash_after_next_charge = True
    with pytest.raises(Crash):
        shop.saga.start(checkout())
    saga = shop.only_saga()
    assert saga.step is SagaStep.CHARGING, "each step is saved on its own"
    assert shop.orders.find(saga.order_id).status == "PENDING"

    assert shop.saga.resume_stuck() == 1
    assert shop.payments.calls == 2, "the charge is sent again with the same key"
    assert shop.payments.captured_cents == 2500, "and the payment service charges once"
    assert shop.inventory.stock["BOOK"] == 99
    assert len(shop.shipping.scheduled) == 1
    assert shop.orders.find(saga.order_id).status == "CONFIRMED"
    assert shop.only_saga().step is SagaStep.DONE
    assert shop.saga.resume_stuck() == 0, "a finished saga is not stuck"


def test_a_crash_while_compensating_is_finished_by_the_next_run(shop):
    shop.inventory.crash_on_next_release = True
    with pytest.raises(Crash):
        shop.saga.start(checkout(quantity=4, address="Atlantis"))
    saga = shop.only_saga()
    assert (saga.step, saga.reason) == (SagaStep.COMPENSATING, "undeliverable")

    assert shop.saga.resume_stuck() == 1
    assert shop.inventory.stock["BOOK"] == 100, "the stock comes back exactly once"
    assert shop.payments.captured_cents == 0
    order = shop.orders.find(saga.order_id)
    assert (order.status, order.reason) == ("CANCELLED", "undeliverable")
    assert shop.only_saga().step is SagaStep.COMPENSATED


def test_resuming_a_finished_saga_only_reports_it(shop):
    first = shop.saga.start(checkout())
    assert shop.saga.resume(shop.only_saga().id) == first
    assert shop.payments.calls == 1
    assert shop.inventory.stock["BOOK"] == 99


# Expand and contract


def test_the_monolith_writes_both_columns_too(shop):
    result = shop.legacy.checkout(checkout())
    assert result.path == "legacy"
    order = shop.orders.find(result.order_id)
    assert (order.customer_name, order.customer) == ("Ada Lovelace", "Ada Lovelace")


def test_the_backfill_copies_old_rows_in_batches_and_never_overwrites(shop):
    old = [shop.old_row(f"Customer {i}") for i in range(1, 4)]
    both = shop.old_row("Old Name", "New Name")
    old += [shop.old_row(f"Customer {i}") for i in range(4, 6)]

    def customers():
        return [shop.orders.find(order_id).customer for order_id in old]

    assert shop.backfill.remaining() == 5
    assert shop.backfill.run_batch(2) == 2
    assert customers() == ["Customer 1", "Customer 2", None, None, None], "lowest ids first"
    assert shop.backfill.remaining() == 3
    assert [shop.backfill.run_batch(2) for _ in range(3)] == [2, 1, 0]
    assert shop.backfill.remaining() == 0
    assert customers() == [f"Customer {i}" for i in range(1, 6)]
    assert shop.orders.find(both).customer == "New Name"


def test_reads_prefer_the_new_column_and_fall_back_to_the_old_one(shop):
    not_yet = shop.old_row("Grace Hopper")
    both = shop.old_row("Old Name", "New Name")
    view = {"id": not_yet, "customer": "Grace Hopper", "status": "CONFIRMED", "reason": None}
    assert shop.client.get(f"/orders/{not_yet}").json() == view
    assert shop.client.get(f"/orders/{both}").json()["customer"] == "New Name"
    assert shop.client.get("/orders/999999").status_code == 404


# Feature flags


@pytest.mark.parametrize(
    ("user", "bucket"), [("ada", 4), ("bob", 44), ("carol", 91), ("josé", 0), ("李雷", 66)]
)
def test_the_bucket_of_a_user_decides(shop, user, bucket):
    shop.flags.set("new-search", bucket)
    assert not shop.rollout.enabled("new-search", user)
    shop.flags.set("new-search", bucket + 1)
    assert shop.rollout.enabled("new-search", user)


def test_raising_the_percentage_only_adds_users(shop):
    users = [f"user-{i}" for i in range(1000)]
    shop.flags.set("new-search", 25)
    quarter = {user for user in users if shop.rollout.enabled("new-search", user)}
    assert quarter == {user for user in users if shop.rollout.enabled("new-search", user)}
    shop.flags.set("new-search", 50)
    half = {user for user in users if shop.rollout.enabled("new-search", user)}
    assert (len(quarter), len(half)) == (271, 533)
    assert quarter < half


def test_the_allow_list_the_kill_switch_and_an_unknown_flag(shop):
    shop.flags.set("beta", 0, ["ada"])
    assert shop.rollout.enabled("beta", "ada")
    assert not shop.rollout.enabled("beta", "bob")
    shop.flags.set("beta", 100)
    assert shop.rollout.enabled("beta", "bob")
    shop.flags.set("beta", 0)
    assert not any(shop.rollout.enabled("beta", f"user-{i}") for i in range(200))
    assert not shop.rollout.enabled("no-such-flag", "ada")


# The endpoint


def test_the_endpoint_routes_by_flag_and_reports_a_cancelled_checkout(shop):
    shop.flags.set(SAGA_CHECKOUT, 0, ["ada"])

    def post(user, **changes):
        body = checkout().model_dump(by_alias=True) | changes
        headers = {"X-User": user} if user else {}
        return shop.client.post("/checkout", json=body, headers=headers)

    cancelled = post("ada", sku="LAMP", quantity=5)
    assert cancelled.status_code == 422
    order_id = cancelled.json()["orderId"]
    assert cancelled.json() == {
        "orderId": order_id,
        "status": "CANCELLED",
        "reason": "out of stock",
        "path": "saga",
    }
    assert shop.client.get(f"/orders/{order_id}").json()["reason"] == "out of stock"

    confirmed = post("bob")
    assert (confirmed.status_code, confirmed.json()["path"]) == (201, "legacy")
    assert len(shop.sagas.all()) == 1, "only the user in the rollout went through the saga"

    assert post("bob", quantity=0).status_code == 400
    assert post("ada", address=" ").status_code == 400
    assert post(None).status_code == 400
