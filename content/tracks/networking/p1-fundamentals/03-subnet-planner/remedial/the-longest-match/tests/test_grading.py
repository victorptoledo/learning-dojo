import random
import time
from ipaddress import IPv4Address, IPv4Network

import pytest
from table import Table


def table(*routes):
    result = Table()
    for route in routes:
        prefix, via = route.split()
        result.add(prefix, via)
    return result


def test_the_borders_of_a_block():
    t = table("10.0.4.0/22 a", "10.0.7.255/32 b")
    assert [t.lookup(a) for a in ("10.0.3.255", "10.0.4.0", "10.0.7.254", "10.0.7.255", "10.0.8.0")] == [None, "a", "a", "b", None]
    assert Table().lookup("1.2.3.4") is None
    assert Table().why("1.2.3.4") == []


def test_changing_the_table():
    t = table("10.0.0.0/8 a", "10.0.0.0/16 b")
    t.add("10.0.0.0/16", "c")
    assert t.lookup("10.0.0.1") == "c"
    t.remove("10.0.0.0/16")
    assert t.lookup("10.0.0.1") == "a"
    with pytest.raises(KeyError):
        t.remove("10.0.0.0/16")


@pytest.mark.parametrize("prefix", ["10.0.0.5/24", "10.0.0.0/33", "10.0.0/8", "x"])
def test_bad_prefixes(prefix):
    with pytest.raises(ValueError):
        Table().add(prefix, "a")


def test_the_same_as_a_slow_search():
    rng = random.Random(3)
    t, routes = Table(), {}
    for _ in range(300):
        network = IPv4Network((rng.getrandbits(12) << 20, rng.randint(0, 14)), strict=False)
        routes[network] = str(rng.randrange(5))
        t.add(str(network), routes[network])
    for _ in range(300):
        address = IPv4Address(rng.getrandbits(32))
        fitting = sorted((n for n in routes if address in n), key=lambda n: -n.prefixlen)
        assert t.why(str(address)) == [f"{n} via {routes[n]}" for n in fitting]
        assert t.lookup(str(address)) == (routes[fitting[0]] if fitting else None)


@pytest.mark.parametrize(
    ("routes", "expected"),
    [
        (["0.0.0.0/0 a", "10.0.0.0/8 a", "10.1.0.0/16 b"], ["10.0.0.0/8"]),
        (["0.0.0.0/0 a", "10.0.0.0/8 b", "10.1.0.0/16 a"], []),
        (["10.0.0.0/23 a", "10.0.0.0/24 b", "10.0.1.0/24 c"], ["10.0.0.0/23"]),
        (["10.0.0.0/23 a", "10.0.0.0/24 b", "10.0.1.0/25 c"], []),
        (["10.0.0.0/23 a", "10.0.0.0/24 b", "10.0.1.0/25 c", "10.0.1.128/25 a"], ["10.0.0.0/23", "10.0.1.128/25"]),
        (["10.0.0.0/24 a", "10.0.1.0/24 a"], []),
        (["10.0.0.0/8 a", "10.0.0.0/16 a", "10.0.0.0/24 a"], ["10.0.0.0/16", "10.0.0.0/24"]),
        ([], []),
    ],
)
def test_lines_that_nobody_needs(routes, expected):
    assert table(*routes).useless() == expected


def test_a_large_table():
    t = Table()
    for i in range(100_000):
        t.add(f"{IPv4Address(i << 8)}/24", str(i))
    start = time.perf_counter()
    for i in range(0, 100_000, 50):
        assert t.lookup(str(IPv4Address((i << 8) + 7))) == str(i)
    assert time.perf_counter() - start < 2
