import copy
import random

import pytest
from linkstate import Way, changes, links, overloaded, table


def network(text):
    """'ab1 bc2' are two cables, with the same cost in both directions."""
    result = {}
    for a, b, cost in ((w[0], w[1], int(w[2:])) for w in text.split()):
        result.setdefault(a, {})[b] = cost
        result.setdefault(b, {})[a] = cost
    return result


def show(says, me="a"):
    return {router: f"{way.cost}{''.join(way.via)}" for router, way in sorted(table(says, me).items())}


def test_both_ends_must_agree():
    says = {"a": {"b": 1, "x": 1}, "b": {"a": 2, "c": 1}, "c": {}}
    assert links(says) == {"a": {"b": 1}, "b": {"a": 2}, "c": {}}
    assert show(says) == {"b": "1b"}
    assert show(says, "c") == {}
    assert says["a"] == {"b": 1, "x": 1}


def test_the_direct_way_is_not_the_best():
    assert show(network("ab10 ac1 cb2 bd1")) == {"b": "3c", "c": "1c", "d": "4c"}


def test_equal_ways():
    assert show(network("ab1 ac1 bd1 cd1 de5")) == {"b": "1b", "c": "1c", "d": "2bc", "e": "7bc"}
    assert show(network("ab2 ac1 cb1 bd1")) == {"b": "2bc", "c": "1c", "d": "3bc"}
    assert show(network("ab1 ac1 ad1 be2 ce1 ef1 df2 eg1 fg1")) == {"b": "1b", "c": "1c", "d": "1d", "e": "2c", "f": "3cd", "g": "3c"}


def test_every_direction_has_its_cost():
    says = {"a": {"b": 1}, "b": {"a": 100, "c": 1}, "c": {"b": 1, "a": 5}}
    says["a"]["c"] = 9
    assert show(says) == {"b": "1b", "c": "2b"}
    assert show(says, "c") == {"a": "5a", "b": "1b"}


def test_somebody_unknown():
    with pytest.raises(KeyError):
        table(network("ab1"), "z")


def test_maintenance():
    says = network("ab1 bc1 ad5 dc5 be1")
    before = copy.deepcopy(says)
    quiet = overloaded(says, "b")
    assert says == before
    assert quiet["b"] == {"a": 65535, "c": 65535, "e": 65535}
    assert show(says) == {"b": "1b", "c": "2b", "d": "5d", "e": "2b"}
    assert show(quiet) == {"b": "1b", "c": "10d", "d": "5d", "e": "65536b"}


def test_what_has_changed():
    before = network("ab1 ac1 bd1 cd1 be1")
    after = network("ab2 ac1 cd1 df1")
    assert changes(before, after, "a") == ["d: via b, c → via c", "e: gone", "f: new, via c"]
    assert changes(before, before, "a") == []


def test_against_a_slow_calculation():
    rng = random.Random(9)
    for _ in range(40):
        names = "abcdefg"
        says = network(" ".join(f"{a}{b}{rng.randint(1, 4)}" for a in names for b in names if a < b and rng.random() < 0.45) or "ab1")
        routers = list(says)
        cost = {(x, y): 0 if x == y else says[x].get(y, 10**6) for x in routers for y in routers}
        for k in routers:
            for x in routers:
                for y in routers:
                    cost[x, y] = min(cost[x, y], cost[x, k] + cost[k, y])
        me = routers[0]
        expected = {
            y: Way(cost[me, y], tuple(sorted(n for n, price in says[me].items() if price + cost[n, y] == cost[me, y])))
            for y in routers
            if y != me and cost[me, y] < 10**6
        }
        assert table(says, me) == expected
