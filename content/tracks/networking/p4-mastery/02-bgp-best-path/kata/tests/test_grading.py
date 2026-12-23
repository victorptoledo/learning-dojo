from itertools import permutations

import pytest

from bgp import Roa, Route, Speaker, best, validity

NET = "192.0.2.0/24"
CUSTOMER, PEER, UP1, UP2 = "10.0.0.1", "10.0.0.2", "10.0.0.3", "10.0.0.4"
RELATIONS = {CUSTOMER: "customer", PEER: "peer", UP1: "provider", UP2: "provider"}


def route(neighbour="10.0.0.9", path=(10, 30), prefix=NET, **more):
    return Route(prefix, path, neighbour, **more)


# ---- validity --------------------------------------------------------------------------

@pytest.mark.parametrize(("prefix", "origin", "expected"), [
    ("192.0.2.0/24", 30, "invalid"), ("198.51.100.0/22", 30, "valid"), ("198.51.100.0/24", 30, "valid"),
    ("198.51.100.0/25", 30, "invalid"), ("198.51.100.0/24", 31, "valid"), ("198.51.100.0/22", 31, "invalid"),
    ("198.51.96.0/21", 30, "not-found"), ("203.0.113.0/24", 30, "not-found"), ("2001:db8::/32", 30, "not-found"),
])
def test_validity(prefix, origin, expected):
    roas = [Roa("198.51.100.0/22", 24, 30), Roa("198.51.100.0/24", 24, 31), Roa("192.0.2.0/24", 24, 0)]
    assert validity(roas, route(prefix=prefix, path=(10, origin))) == expected


# ---- best ------------------------------------------------------------------------------

def test_each_step_in_turn():
    base = route(igp_cost=9)
    assert best([base, route("10.0.0.8", (1, 2, 3, 4), local_pref=101)]).local_pref == 101
    assert best([base, route("10.0.0.8", (30,), igp_cost=99)]).as_path == (30,)
    assert best([base, route("10.0.0.10", igp_cost=5)]).igp_cost == 5
    assert best([base, route("10.0.0.10", igp_cost=9)]) == base, "9 is lower than 10 as a number"


def test_med_only_between_routes_of_the_same_neighbour_as():
    near = route("10.0.0.8", (10, 30), med=50, igp_cost=1)
    far = route("10.0.0.7", (10, 30), med=10, igp_cost=9)
    other = route("10.0.0.6", (20, 30), med=90, igp_cost=5)
    assert best([near, far]) == far
    assert best([near, other]) == near
    for order in permutations([near, far, other]):
        assert best(list(order)) == other, "near loses to far on MED, then far loses to other on IGP cost"


def test_med_counts_only_among_routes_still_in_the_race():
    longer = route("10.0.0.7", (10, 5, 30), med=0)
    short = route("10.0.0.8", (10, 30), med=50, igp_cost=1)
    other = route("10.0.0.6", (20, 30), igp_cost=5)
    assert best([longer, short, other]) == short


def test_nothing_to_choose():
    with pytest.raises(ValueError):
        best([])


# ---- Speaker ---------------------------------------------------------------------------

def speaker(*routes, roas=()):
    made = Speaker(65000, RELATIONS, roas)
    for item in routes:
        made.receive(item)
    return made


def test_customers_then_peers_then_providers():
    made = speaker(route(UP1, (30,)), route(PEER, (5, 30)), route(CUSTOMER, (1, 2, 30)))
    assert [made.table()[NET].neighbour, made.table()[NET].local_pref] == [CUSTOMER, 300]
    made.withdraw(CUSTOMER, NET)
    assert [made.table()[NET].neighbour, made.table()[NET].local_pref] == [PEER, 200]
    made.neighbour_down(PEER)
    assert [made.table()[NET].neighbour, made.table()[NET].local_pref] == [UP1, 100]
    made.neighbour_down(UP1)
    assert made.table() == {}


def test_the_local_pref_a_neighbour_sends_is_ignored():
    made = speaker(route(UP1, local_pref=999), route(PEER, (5, 6, 7)))
    assert made.table()[NET].neighbour == PEER


def test_a_new_announcement_replaces_the_old_one():
    made = speaker(route(UP1, (30,)), route(UP2, (5, 30)))
    made.receive(route(UP1, (1, 2, 3, 30)))
    assert made.table()[NET].neighbour == UP2


def test_loops_are_rejected_and_remove_the_old_route():
    made = speaker(route(UP1, (10, 30)))
    made.receive(route(UP1, (10, 65000, 30)))
    assert made.table() == {}


def test_a_hijack_is_dropped():
    roas = [Roa(NET, 24, 30)]
    made = speaker(route(UP1, (10, 20, 30)), route(CUSTOMER, (666,)), route(CUSTOMER, (30,), "192.0.2.0/25"), roas=roas)
    assert made.lookup("192.0.2.7").neighbour == UP1


def test_unknown_neighbours_and_routes():
    made = speaker()
    with pytest.raises(ValueError):
        made.receive(route("10.9.9.9"))
    made.withdraw(UP1, NET)
    made.neighbour_down(UP1)


def test_the_longest_prefix_beats_any_preference():
    made = speaker(route(CUSTOMER, (30,), "192.0.0.0/16"), route(UP1, (1, 2, 3), NET), route(UP2, (9,), "0.0.0.0/0"))
    assert made.lookup("192.0.2.7").neighbour == UP1
    assert made.lookup("192.0.3.7").neighbour == CUSTOMER
    assert made.lookup("8.8.8.8").neighbour == UP2
    assert speaker().lookup("8.8.8.8") is None


# ---- announce --------------------------------------------------------------------------

def full():
    return speaker(
        route(CUSTOMER, (30,), "192.0.2.0/24", med=5, igp_cost=7), route(PEER, (40,), "198.51.100.0/24"),
        route(UP1, (1, 50), "203.0.113.0/24"), route(UP2, (1, 2, 50), "203.0.113.0/24"),
    )


def prefixes(routes):
    return [item.prefix for item in routes]


def test_customers_hear_everything_but_their_own():
    assert prefixes(full().announce(CUSTOMER)) == ["198.51.100.0/24", "203.0.113.0/24"]


@pytest.mark.parametrize("neighbour", [PEER, UP1, UP2])
def test_peers_and_providers_hear_only_customers(neighbour):
    assert prefixes(full().announce(neighbour)) == ["192.0.2.0/24"]


def test_what_is_announced():
    assert full().announce(PEER) == [Route("192.0.2.0/24", (65000, 30), CUSTOMER)]


def test_only_the_best_route_is_announced():
    made = full()
    made.receive(route(CUSTOMER, (30, 40), "198.51.100.0/24"))
    assert prefixes(made.announce(UP1)) == ["192.0.2.0/24", "198.51.100.0/24"]
    made.withdraw(CUSTOMER, "198.51.100.0/24")
    assert prefixes(made.announce(UP1)) == ["192.0.2.0/24"], "the peer's route is not for providers"
