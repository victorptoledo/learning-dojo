import itertools

import pytest
from replica import Change, Replica


def change(text):
    """'u1x@5' writes x into the key 1 at the position 5. 'd1@6' deletes it. 't@7' empties the table."""
    what, position = text.split("@")
    key = what[1] if len(what) > 1 else None
    row = {"v": what[2:]} if what[0] in "rcu" else None
    return Change(what[0], "t", key, row, int(position))


def play(text, replica=None):
    replica = replica or Replica()
    effects = [replica.apply([change(part)]) for part in text.split()]
    return " ".join(f"{k}{row['v']}" for k, row in sorted(replica.rows("t").items())), effects


@pytest.mark.parametrize(
    "log",
    ["r1a@1 u1b@2 u1c@3 d1@4", "c1a@1 d1@2 c1b@3 u2x@4", "c1a@1 c2a@2 t@3 c1b@4", "t@1 c1a@2 d1@3 t@4", "r1a@1 t@2 u1b@3 t@4 c2z@5"],
)
def test_every_order_gives_the_same(log):
    right, _ = play(log)
    for order in itertools.permutations(log.split()):
        assert play(" ".join(order))[0] == right, order


def test_the_dead_stay_dead():
    assert play("d1@9 u1a@5") == ("", [1, 0])
    assert play("d1@9 u1a@5 c1b@10") == ("1b", [1, 0, 1])


def test_twice_has_no_effect():
    assert play("c1a@1 c1a@1 u1b@2 c1a@1 u1b@2 t@3 t@3 u1b@2") == ("", [1, 0, 1, 0, 0, 1, 0, 0])


def test_emptying_a_table():
    assert play("c1a@1 c2b@5 t@3 c3c@2 c4d@4") == ("2b 4d", [1, 1, 1, 0, 1])


def test_tables_are_separate():
    replica = Replica()
    done = replica.apply([Change("c", "a", 1, {"x": 1}, 1), Change("c", "b", 1, {"x": 2}, 2), Change("t", "a", None, None, 3)])
    assert done == 3
    assert replica.rows("a") == {}
    assert replica.rows("b") == {1: {"x": 2}}
    assert replica.rows("c") == {}


def test_nobody_changes_it_from_outside():
    replica = Replica()
    replica.apply([Change("c", "a", ("k", 1), {"x": [1]}, 1)])
    rows = replica.rows("a")
    rows[("k", 1)]["x"].append(2)
    rows.clear()
    assert replica.rows("a") == {("k", 1): {"x": [1]}}


def test_the_position_for_a_restart():
    replica = Replica()
    assert replica.position == 0
    play("c1a@7 c1b@3", replica)
    assert replica.position == 7
    play("t@20 u1c@12", replica)
    assert replica.position == 20


def test_forgetting_the_dead():
    replica = Replica()
    play("c1a@1 d1@2 d2@3 c3x@4 d4@5", replica)
    assert replica.forget(5) == 2
    assert replica.forget(5) == 0
    assert play("u1z@4 u2z@3 u4z@5 u5z@5 u3y@4", replica) == ("3x 5z", [0, 0, 0, 1, 0])
    assert replica.forget(2) == 0
    assert play("u1z@4", replica) == ("3x 5z", [0])
    assert replica.forget(6) == 1
