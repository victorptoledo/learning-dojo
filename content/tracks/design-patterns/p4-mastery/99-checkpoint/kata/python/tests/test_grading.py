import ast
import dataclasses
import inspect
from pathlib import Path

import pytest
from channel import Channel
from dispatcher import Dispatcher


@pytest.fixture
def dispatcher() -> Dispatcher:
    return Dispatcher()


# ---- behaviour ------------------------------------------------------------------


def test_email_is_sent_at_any_hour_and_costs_nothing(dispatcher):
    for hour in (0, 6, 7, 21, 22, 23):
        assert dispatcher.send("email", "ana", f"hello {hour}", hour), f"hour {hour}"
    assert len(dispatcher.sent()) == 6
    assert dispatcher.sent()[0] == "EMAIL ana: hello 0"
    assert dispatcher.cost_cents() == 0
    assert dispatcher.held() == []


def test_sms_is_cut_at_160_characters_and_costs_five_cents(dispatcher):
    exact, longer = "a" * 160, "b" * 161
    assert dispatcher.send("sms", "bo", exact, 12)
    assert dispatcher.send("sms", "bo", longer, 12)
    assert dispatcher.sent()[0] == "SMS bo: " + exact, "160 characters fit"
    assert dispatcher.sent()[1] == "SMS bo: " + "b" * 157 + "..."
    assert dispatcher.cost_cents() == 10


def test_push_keeps_the_first_40_characters_and_costs_one_cent(dispatcher):
    assert dispatcher.send("push", "cy", "p" * 45, 9)
    assert dispatcher.send("push", "cy", "short", 9)
    assert dispatcher.sent() == ["PUSH cy: " + "p" * 40, "PUSH cy: short"]
    assert dispatcher.cost_cents() == 2


def test_quiet_hours_run_from_22_to_7(dispatcher):
    assert dispatcher.send("sms", "d", "at 21", 21)
    assert not dispatcher.send("sms", "d", "at 22", 22)
    assert not dispatcher.send("push", "d", "at 0", 0)
    assert not dispatcher.send("push", "d", "at 6", 6)
    assert dispatcher.send("push", "d", "at 7", 7)
    assert dispatcher.sent() == ["SMS d: at 21", "PUSH d: at 7"]
    assert dispatcher.held() == ["SMS d: at 22", "PUSH d: at 0", "PUSH d: at 6"]
    assert dispatcher.cost_cents() == 6, "held messages cost nothing until they are sent"


def test_held_messages_go_out_in_order_once_quiet_hours_end(dispatcher):
    dispatcher.send("push", "e", "first", 23)
    dispatcher.send("sms", "e", "second", 23)
    dispatcher.send("email", "e", "third", 23)
    assert dispatcher.release_held(23) == 0
    assert dispatcher.release_held(6) == 0
    assert dispatcher.held() == ["PUSH e: first", "SMS e: second"]
    assert dispatcher.release_held(7) == 2
    assert dispatcher.sent() == ["EMAIL e: third", "PUSH e: first", "SMS e: second"]
    assert dispatcher.held() == []
    assert dispatcher.cost_cents() == 6
    assert dispatcher.release_held(12) == 0, "nothing left to release"


def test_bad_input_is_refused_with_its_message(dispatcher):
    with pytest.raises(ValueError, match="^unknown channel: fax$"):
        dispatcher.send("fax", "f", "hi", 10)
    with pytest.raises(ValueError, match="^unknown channel: SMS$"):
        dispatcher.send("SMS", "f", "hi", 10)
    with pytest.raises(ValueError, match="^text is required$"):
        dispatcher.send("sms", "f", "   ", 10)
    with pytest.raises(ValueError):
        dispatcher.send("email", "f", None, 10)
    with pytest.raises(ValueError, match="^hour must be 0-23$"):
        dispatcher.send("email", "f", "hi", 24)
    with pytest.raises(ValueError):
        dispatcher.send("email", "f", "hi", -1)
    with pytest.raises(ValueError):
        dispatcher.release_held(24)
    assert dispatcher.sent() == [], "nothing is sent on a refusal"


def test_the_lists_handed_out_are_copies(dispatcher):
    dispatcher.send("email", "g", "one", 10)
    dispatcher.send("sms", "g", "two", 23)
    dispatcher.sent().clear()
    dispatcher.held().clear()
    assert dispatcher.sent() == ["EMAIL g: one"]
    assert dispatcher.held() == ["SMS g: two"]


def test_each_channel_owns_its_rules():
    email, sms, push = Channel.parse("email"), Channel.parse("sms"), Channel.parse("push")
    assert [email.cost_cents(), sms.cost_cents(), push.cost_cents()] == [0, 5, 1]
    assert [email.waits_for_quiet_hours(), sms.waits_for_quiet_hours(), push.waits_for_quiet_hours()] == [False, True, True]
    assert email.format("h", "hi") == "EMAIL h: hi"
    assert push.format("h", "x" * 41) == "PUSH h: " + "x" * 40
    with pytest.raises(ValueError, match="^unknown channel: pigeon$"):
        Channel.parse("pigeon")


# ---- structure ------------------------------------------------------------------


def modules() -> list[Path]:
    return sorted(p for p in Path(".").rglob("*.py") if p.parts[0] not in ("tests", ".venv"))


def code_lines(path: Path, first: int, last: int) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()[first - 1 : last]
    return sum(1 for line in lines if line.strip() and not line.strip().startswith("#"))


def test_structure_channel_is_a_closed_family_of_three_dataclasses():
    assert inspect.isabstract(Channel), "Channel should be an abstract base class"
    subclasses = Channel.__subclasses__()
    assert len(subclasses) == 3, "email, sms and push"
    for subclass in subclasses:
        assert dataclasses.is_dataclass(subclass), f"{subclass.__name__} should be a dataclass"
        assert subclass.__dataclass_params__.frozen, f"{subclass.__name__} should be frozen"


def test_structure_the_needless_indirection_is_gone():
    for path in modules():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                assert not node.name.endswith(("Factory", "Provider", "Strategy")), (
                    f"remove {node.name}: one closed family of channels replaces the chain"
                )
            if isinstance(node, ast.Global):
                assert False, f"{path}: global is global mutable state"
            name = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""
            assert name not in ("get_instance", "_instance", "instance"), f"{path} still has a singleton"


def test_structure_each_channel_name_is_written_once():
    text = "\n".join(p.read_text(encoding="utf-8") for p in modules())
    for channel in ("email", "sms", "push"):
        mentions = text.count(f'"{channel}"') + text.count(f"'{channel}'")
        assert mentions <= 1, f'the literal "{channel}" should appear at most once (in Channel.parse)'


def test_structure_functions_are_short_and_the_dispatcher_is_small(dispatcher):
    for path in modules():
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = code_lines(path, node.body[0].lineno, node.end_lineno or node.lineno)
                assert length <= 15, f"{path}: {node.name} has {length} lines; keep each under 16"
    path = Path("dispatcher.py")
    lines = code_lines(path, 1, len(path.read_text(encoding="utf-8").splitlines()))
    assert lines <= 60, f"dispatcher.py has {lines} lines; keep it to 60"
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        assert not isinstance(node, ast.Match), "the dispatcher should not match on the channel"
        if isinstance(node, ast.Compare):
            operands = [node.left, *node.comparators]
            assert not any(isinstance(o, ast.Constant) and isinstance(o.value, str) for o in operands), (
                f"dispatcher.py:{node.lineno} should not compare channel names"
            )
    lists = [value for value in vars(dispatcher).values() if isinstance(value, list)]
    assert len(lists) <= 2, "no parallel lists: keep each held message with its channel"
