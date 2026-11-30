import ast
import dataclasses
from collections.abc import Callable
from pathlib import Path

import pytest
from errors import IllegalTransition
from order import Order
from order_state import Cancelled, Created, Delivered, OrderState, Paid, Shipped


def refused(message: str, transition: Callable[[], object]) -> None:
    with pytest.raises(IllegalTransition) as raised:
        transition()
    assert str(raised.value) == message


def order_class() -> ast.ClassDef:
    tree = ast.parse(Path("order.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Order":
            return node
    pytest.fail("order.py should define the class Order")


def test_every_illegal_transition_is_refused_with_the_old_message():
    created = Order("a", 100)
    refused("cannot deliver an order that is created", created.deliver)

    paid = Order("b", 100)
    paid.pay()
    refused("cannot pay an order that is paid", paid.pay)
    refused("cannot deliver an order that is paid", paid.deliver)

    shipped = Order("c", 100)
    shipped.pay()
    shipped.ship("T")
    refused("cannot cancel an order that is shipped", lambda: shipped.cancel("late"))
    refused("cannot pay an order that is shipped", shipped.pay)

    delivered = Order("d", 100)
    delivered.pay()
    delivered.ship("T")
    delivered.deliver()
    refused("cannot ship an order that is delivered", lambda: delivered.ship("T2"))
    refused("cannot cancel an order that is delivered", lambda: delivered.cancel("x"))

    cancelled = Order("e", 100)
    cancelled.cancel("dup")
    refused("cannot pay an order that is cancelled", cancelled.pay)
    refused("cannot cancel an order that is cancelled", lambda: cancelled.cancel("again"))


def test_a_failed_transition_leaves_the_order_as_it_was():
    order = Order("f", 500)
    order.pay()
    with pytest.raises(ValueError):
        order.ship(" ")
    with pytest.raises(IllegalTransition):
        order.deliver()
    assert order.state == Paid(500)
    assert order.status == "PAID"


def test_states_carry_only_their_own_data():
    order = Order("g", 4200)
    assert order.state == Created(4200)
    order.pay()
    order.ship("TRK-1")
    assert order.state == Shipped("TRK-1")
    order.deliver()
    assert order.state == Delivered("TRK-1")
    assert order.history == (Created(4200), Paid(4200), Shipped("TRK-1"), Delivered("TRK-1"))


def test_cancelling_refunds_only_what_was_paid():
    unpaid = Order("h", 700)
    unpaid.cancel("out of stock")
    assert unpaid.state == Cancelled("out of stock", 0)
    assert unpaid.describe() == "h: cancelled (out of stock), refunded 0.00"

    paid = Order("i", 705)
    paid.pay()
    paid.cancel("fraud")
    assert paid.state == Cancelled("fraud", 705)
    assert paid.describe() == "i: cancelled (fraud), refunded 7.05"


def test_transitions_work_on_the_states_alone():
    state = Created(300).pay().ship("X").deliver()
    assert state == Delivered("X")
    assert isinstance(Paid(1).cancel("r"), Cancelled)
    refused("cannot deliver an order that is created", lambda: Created(1).deliver())
    assert state.name == "delivered"


def test_structure_the_state_is_a_closed_family_of_frozen_dataclasses():
    family = {cls.__name__ for cls in OrderState.__subclasses__()}
    assert family == {"Created", "Paid", "Shipped", "Delivered", "Cancelled"}, (
        "exactly the five states should subclass OrderState"
    )
    for cls in OrderState.__subclasses__():
        assert dataclasses.is_dataclass(cls) and cls.__dataclass_params__.frozen, (
            f"{cls.__name__} should be a frozen dataclass"
        )
    assert {field.name for field in dataclasses.fields(Shipped)} == {"tracking"}, "Shipped carries only its tracking"


def test_structure_the_order_holds_a_state_not_a_status_string():
    order = Order("j", 100)
    held = list(vars(order).values())
    texts = [value for value in held if isinstance(value, str)]
    states = [value for value in held if isinstance(value, OrderState)
              or isinstance(value, (list, tuple)) and all(isinstance(item, OrderState) for item in value)]
    assert len(texts) == 1 and len(texts) + len(states) == len(held), (
        "Order should hold its id and its states (the current one and the history), nothing else"
    )
    code = order_class()
    for node in ast.walk(code):
        if isinstance(node, ast.Compare):
            assert not any(isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops), (
                "Order should not compare status strings"
            )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id != "isinstance", "use a match over the states instead of isinstance"
    describe = next(node for node in ast.walk(code) if isinstance(node, ast.FunctionDef) and node.name == "describe")
    assert any(isinstance(node, ast.Match) for node in ast.walk(describe)), (
        "describe() should match on the state's class"
    )
