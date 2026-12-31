import math
import random
import sys
from string import ascii_uppercase

import pytest
from flight_network import FlightNetwork
from time_limit import time_limit

LIMIT = 6


def code(index, length):
    """A code of this length for an index: 0 → AAAAA, 1 → AAAAB, ..."""
    letters = ""
    for _ in range(length):
        index, letter = divmod(index, 26)
        letters = ascii_uppercase[letter] + letters
    return letters


# ---- slow references on small networks ----


def slow_region(routes, start):
    region = {start}
    for _ in routes:
        region |= {x for a, b, _ in routes if a in region or b in region for x in (a, b)}
    return region


def slow_within(routes, at, target, flights):
    """The cheapest walk, by trying every walk."""
    best = 0 if at == target else math.inf
    if flights:
        rest = [p + slow_within(routes, b, target, flights - 1) for a, b, p in routes if a == at]
        best = min([best, *rest])
    return best


def slow_network(names, routes):
    """Prim's algorithm, looking at every route in every step."""
    joined, total = {names[0]}, 0
    while len(joined) < len(names):
        leaving = [(p, a, b) for a, b, p in routes if (a in joined) != (b in joined)]
        if not leaving:
            return -1
        price, a, b = min(leaving)
        joined |= {a, b}
        total += price
    return total


def or_minus_one(price):
    return -1 if price == math.inf else price


def test_every_answer_matches_slow_references_on_random_networks():
    rng = random.Random(31)
    for _ in range(300):
        size = rng.randint(2, 7)
        names = list({"".join(rng.choices("ABC", k=rng.randint(1, 3))) for _ in range(size)})
        net, routes = FlightNetwork(), []
        for name in names:
            net.add_airport(name)
        for _ in range(rng.randrange(2 * size)):
            a, b, x, y = (rng.choice(names) for _ in range(4))
            if a == b:
                continue
            price = rng.choice((0, rng.randrange(30)))
            net.add_route(a, b, price)
            routes.append((a, b, price))
            assert net.connected(x, y) is (y in slow_region(routes, x)), (x, y, routes)
        for _ in range(6):
            a, b, flights = rng.choice(names), rng.choice(names), rng.randrange(4)
            expected = or_minus_one(slow_within(routes, a, b, min(len(names) - 1, 5)))
            if len(names) <= 6:
                assert net.cheapest(a, b) == expected, (a, b, routes)
            expected = or_minus_one(slow_within(routes, a, b, flights))
            assert net.cheapest_within(a, b, flights) == expected, (a, b, flights, routes)
        assert net.network_cost() == slow_network(names, routes), (names, routes)
        degree = {name: sum(name in route[:2] for route in routes) for name in names}
        for prefix in ("", names[0][:1], names[0]):
            limit = rng.randrange(4)
            hits = [name for name in names if name.startswith(prefix)]
            expected = sorted(hits, key=lambda name: (-degree[name], name))[:limit]
            assert net.suggest(prefix, limit) == expected, (prefix, limit, degree)


def network(*routes):
    net = FlightNetwork()
    for start, to, price in routes:
        net.add_route(start, to, price)
    return net


def test_the_flight_limit_counts_flights_not_the_cheapest_path_found_first():
    net = network(("A", "B", 1), ("B", "C", 1), ("C", "D", 1), ("A", "C", 5))
    # The cheapest way to C has two flights; within two flights to D, C must be reached in one.
    assert net.cheapest("A", "D") == 3
    assert [net.cheapest_within("A", "D", limit) for limit in (1, 2, 3)] == [-1, 6, 3]
    assert net.cheapest_within("A", "A", 0) == 0
    assert net.cheapest_within("A", "B", 0) == -1


def test_one_round_adds_at_most_one_flight_whatever_the_order_of_the_routes():
    net = network(("A", "B", 1), ("B", "C", 1), ("C", "D", 1), ("D", "E", 1), ("A", "E", 100))
    prices = [net.cheapest_within("A", "E", limit) for limit in (1, 2, 3, 4, sys.maxsize)]
    assert prices == [100, 100, 100, 4, 4]


def test_parallel_routes_zero_prices_and_one_way_routes():
    net = network(("A", "B", 9), ("A", "B", 4), ("B", "C", 0), ("C", "A", 0))
    assert net.cheapest("A", "C") == 4
    assert net.cheapest("B", "A") == 0
    assert net.cheapest("C", "C") == 0
    assert net.network_cost() == 0
    assert net.suggest("", 10) == ["A", "B", "C"]
    assert net.suggest("Z", 3) == []
    assert net.suggest("A", 0) == []


def test_networks_of_one_airport_or_none():
    net = FlightNetwork()
    assert net.network_cost() == 0
    net.add_airport("SOLO")
    net.add_airport("SOLO")
    assert net.network_cost() == 0
    assert net.connected("SOLO", "SOLO")
    assert net.cheapest("SOLO", "SOLO") == 0
    assert net.suggest("SO", 2) == ["SOLO"]
    net.add_airport("DUO")
    assert net.network_cost() == -1
    assert not net.connected("SOLO", "DUO")


def test_bad_input_is_refused():
    net = network(("LIS", "MAD", 1))
    for bad in ("", "lis", "L1S", "ABCDEFGHI", "LÍS", " LIS", "LIS\n"):
        with pytest.raises(ValueError):
            net.add_airport(bad)
        with pytest.raises(ValueError):
            net.add_route(bad, "LIS", 1)
    for ask in (
        lambda: net.connected("LIS", "OPO"),
        lambda: net.cheapest("OPO", "LIS"),
        lambda: net.cheapest_within("LIS", "OPO", 2),
        lambda: net.cheapest_within("LIS", "MAD", -1),
        lambda: net.suggest("l", 3),
        lambda: net.suggest("L", -1),
    ):
        with pytest.raises(ValueError):
            ask()
    # a refused route leaves nothing behind
    for start, to, price in (("OPO", "OPO", 1), ("OPO", "FAO", -1), ("OPO", "fao", 1)):
        with pytest.raises(ValueError):
            net.add_route(start, to, price)
    with pytest.raises(ValueError):
        net.cheapest("OPO", "LIS")
    assert net.network_cost() == 1


# ---- scale ----


def test_regions_answer_while_routes_arrive():
    size = 40_000
    rng = random.Random(7)
    names = [code(i, 4) for i in range(size)]
    with time_limit(LIMIT):
        net = FlightNetwork()
        for name in names:
            net.add_airport(name)
        for i in range(size):
            # a long chain first (deep trees without union by size), then random routes
            a, b = names[i : i + 2] if i < size // 2 else rng.sample(names, 2)
            net.add_route(a, b, 1)
            net.connected(rng.choice(names), rng.choice(names))
        assert net.connected(names[0], names[size // 2])


def big_network(size, extra, seed):
    rng = random.Random(seed)
    names = [code(i, 5) for i in range(size)]
    backbone = [(a, b, 1_000) for a, b in zip(names, names[1:], strict=False)]
    shortcuts = [(*rng.sample(names, 2), rng.randint(1, 500)) for _ in range(extra)]
    return names, network(*backbone, *shortcuts)


def test_cheapest_fares_and_flight_limits_on_a_large_network():
    rng = random.Random(12)
    with time_limit(LIMIT):
        names, net = big_network(10_000, 50_000, seed=11)
        for _ in range(10):
            a, b = rng.sample(names, 2)
            best = net.cheapest(a, b)
            few, more = net.cheapest_within(a, b, 3), net.cheapest_within(a, b, 8)
            assert 0 <= best
            assert more == -1 or best <= more
            assert few == -1 or best <= more <= few


def test_a_huge_flight_limit_on_a_long_chain():
    names = [code(i, 4) for i in range(20_000)]
    with time_limit(LIMIT):
        net = network(*((a, b, 2) for a, b in zip(names, names[1:], strict=False)))
        for limit, price in ((sys.maxsize, 39_998), (19_999, 39_998), (19_998, -1), (50, -1)):
            assert net.cheapest_within(names[0], names[-1], limit) == price


def test_network_cost_on_a_large_network():
    with time_limit(LIMIT):
        names, net = big_network(10_000, 50_000, seed=31)
        first = net.network_cost()
        assert first > 0
        net.add_route(names[0], names[-1], 0)
        assert net.network_cost() <= first


def test_suggestions_only_look_below_the_prefix():
    size = 30_000
    rng = random.Random(51)
    names = [code(3 * i, 5) for i in range(size)]
    with time_limit(LIMIT):
        net = FlightNetwork()
        for name in names:
            net.add_airport(name)
        for _ in range(size // 2):
            net.add_route(*rng.sample(names, 2), 1)
        for _ in range(6_000):
            prefix = rng.choice(names)[:3]
            found = net.suggest(prefix, 5)
            assert found
            assert all(name.startswith(prefix) for name in found)
