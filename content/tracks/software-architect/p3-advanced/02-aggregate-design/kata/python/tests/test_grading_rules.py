import pytest
from orders.events import OrderCancelled, OrderSubmitted
from orders.ids import CustomerId, OrderId
from orders.money import Money
from orders.order import Order, OrderStatus
from orders.order_line import OrderLine
from orders.order_repository import OrderRepository
from orders.order_service import OrderService


def eur(cents: int) -> Money:
    return Money(cents, "EUR")


@pytest.fixture
def order() -> Order:
    return Order(OrderId("o-1"), CustomerId("c-1"), "EUR")


def test_an_empty_draft_totals_zero(order):
    assert order.total == eur(0)
    assert order.status is OrderStatus.DRAFT
    assert (order.id, order.customer_id) == (OrderId("o-1"), CustomerId("c-1"))
    assert order.pull_events() == []


def test_the_same_sku_adds_up_at_the_same_price_only(order):
    order.add_line("pen", 2, eur(150))
    order.add_line("pen", 3, eur(150))
    with pytest.raises(ValueError, match="^price changed for pen$"):
        order.add_line("pen", 1, eur(160))
    assert list(order.lines) == [OrderLine("pen", 5, eur(150))]


def test_bad_lines_are_refused(order):
    for quantity, price in ((0, eur(150)), (1, Money(150, "USD"))):
        with pytest.raises(ValueError):
            order.add_line("pen", quantity, price)
    assert list(order.lines) == []


def test_at_most_ten_skus(order):
    for i in range(10):
        order.add_line(f"sku-{i}", 1, eur(100))
    with pytest.raises(RuntimeError, match="^an order has at most 10 lines$"):
        order.add_line("sku-10", 1, eur(100))
    order.add_line("sku-3", 1, eur(100))
    assert len(order.lines) == 10
    assert order.total == eur(1100)


def test_the_total_limit_is_kept_and_a_refusal_changes_nothing(order):
    order.add_line("car", 1, eur(999_000))
    order.add_line("pen", 10, eur(100))
    before = list(order.lines)
    for sku, price in (("pen", eur(100)), ("ink", eur(1))):
        with pytest.raises(RuntimeError, match="^order total above limit$"):
            order.add_line(sku, 1, price)
    assert list(order.lines) == before
    assert order.total == eur(1_000_000)


def test_removing_lines(order):
    order.add_line("pen", 1, eur(100))
    order.add_line("ink", 1, eur(300))
    order.remove_line("pen")
    assert list(order.lines) == [OrderLine("ink", 1, eur(300))]
    with pytest.raises(ValueError):
        order.remove_line("pen")


def test_submitting_records_the_total_and_freezes_the_order(order):
    with pytest.raises(RuntimeError, match="^an empty order cannot be submitted$"):
        order.submit()
    order.add_line("pen", 2, eur(100))
    order.submit()
    assert order.pull_events() == [OrderSubmitted(OrderId("o-1"), CustomerId("c-1"), eur(200))]
    assert order.pull_events() == []
    for command in (
        lambda: order.add_line("ink", 1, eur(1)),
        lambda: order.remove_line("pen"),
        order.submit,
    ):
        with pytest.raises(RuntimeError):
            command()
    assert list(order.lines) == [OrderLine("pen", 2, eur(100))]
    assert order.status is OrderStatus.SUBMITTED


def test_cancelling_once_from_draft_or_submitted(order):
    order.add_line("pen", 1, eur(100))
    order.submit()
    order.cancel("changed my mind")
    assert order.status is OrderStatus.CANCELLED
    assert order.pull_events() == [
        OrderSubmitted(OrderId("o-1"), CustomerId("c-1"), eur(100)),
        OrderCancelled(OrderId("o-1"), "changed my mind"),
    ]
    with pytest.raises(RuntimeError):
        order.cancel("again")
    assert order.pull_events() == []
    draft = Order(OrderId("o-2"), CustomerId("c-1"), "EUR")
    draft.cancel("never mind")
    assert draft.status is OrderStatus.CANCELLED


def test_the_service_loads_calls_saves_and_publishes():
    orders, published = OrderRepository(), []
    service = OrderService(orders, published.append)
    order_id = service.create("o-9", "c-7", "EUR")
    service.add_line(order_id, "pen", 3, eur(100))
    service.submit(order_id)
    service.cancel(order_id, "late")
    assert published == [
        OrderSubmitted(OrderId("o-9"), CustomerId("c-7"), eur(300)),
        OrderCancelled(OrderId("o-9"), "late"),
    ]
    saved = orders.find(order_id)
    assert saved is not None and saved.status is OrderStatus.CANCELLED
    with pytest.raises(ValueError):
        service.submit(OrderId("nope"))
