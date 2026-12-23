import pytest

from office import BROADCAST, Frame, Host, Network, Router, Switch, Trace, diagnose, first_hop, next_hop, trace

PORTS = {"p1": 10, "p2": 10, "p3": 20, "p4": 20, "p5": 10}


def test_flooding_stays_inside_the_vlan():
    switch = Switch(PORTS)
    assert switch.receive("p1", Frame("aa", "zz")) == ["p2", "p5"]
    assert switch.receive("p3", Frame("cc", BROADCAST)) == ["p4"]


def test_a_mac_known_in_another_vlan_is_still_unknown_here():
    switch = Switch(PORTS)
    switch.receive("p3", Frame("cc", BROADCAST))
    assert switch.receive("p1", Frame("aa", "cc")) == ["p2", "p5"]


def test_a_mac_that_moves_is_relearned():
    switch = Switch(PORTS)
    switch.receive("p1", Frame("aa", BROADCAST))
    assert switch.receive("p2", Frame("bb", "aa")) == ["p1"]
    switch.receive("p5", Frame("aa", BROADCAST))
    assert switch.receive("p2", Frame("bb", "aa")) == ["p5"]


def test_a_frame_for_the_port_it_came_from_goes_nowhere():
    switch = Switch(PORTS)
    switch.receive("p1", Frame("aa", BROADCAST))
    assert switch.receive("p1", Frame("bb", "aa")) == []


def test_broadcast_floods_even_if_someone_used_it_as_a_source():
    switch = Switch(PORTS)
    switch.receive("p2", Frame(BROADCAST, "aa"))
    assert switch.receive("p1", Frame("aa", BROADCAST)) == ["p2", "p5"]


def test_unknown_port():
    with pytest.raises(ValueError):
        Switch(PORTS).receive("p9", Frame("aa", "bb"))


def test_first_hop_uses_the_prefix_not_the_look_of_the_address():
    host = Host("10.0.10.20/23", "10.0.10.1")
    assert first_hop(host, "10.0.11.7") == "10.0.11.7"
    assert first_hop(host, "10.0.12.7") == "10.0.10.1"
    assert first_hop(Host("10.0.10.20/24"), "8.8.8.8") is None


def test_longest_prefix_wins_in_any_order():
    router = Router(
        ("10.0.1.1/24", "192.168.0.1/30"),
        {"0.0.0.0/0": "192.168.0.2", "10.0.0.0/8": "10.0.1.254", "10.0.1.128/25": "10.0.1.253"},
    )
    assert next_hop(router, "10.0.1.7") == "10.0.1.7"
    assert next_hop(router, "10.0.1.200") == "10.0.1.253"
    assert next_hop(router, "10.9.9.9") == "10.0.1.254"
    assert next_hop(router, "8.8.8.8") == "192.168.0.2"
    assert next_hop(Router(("10.0.1.1/24",)), "8.8.8.8") is None


def office(**changes) -> Network:
    hosts = {
        "laptop": Host("10.0.10.20/24", "10.0.10.1"),
        "desk": Host("10.0.10.21/24", "10.0.10.1"),
        "printer": Host("10.0.20.5/24", "10.0.20.1"),
        "camera": Host("10.0.30.9/24", "10.0.30.1"),
    }
    routers = {
        "r1": Router(("10.0.10.1/24", "10.0.20.1/24", "10.0.0.1/30"), {"0.0.0.0/0": "10.0.0.2"}),
        "r2": Router(("10.0.30.1/24", "10.0.0.2/30"), {"10.0.10.0/24": "10.0.0.1", "10.0.20.0/24": "10.0.0.1"}),
    }
    for name, value in changes.items():
        (hosts if isinstance(value, Host) else routers)[name] = value
    return Network(hosts, routers)


def test_delivery_on_the_same_network_and_across_two_routers():
    assert trace(office(), "laptop", "10.0.10.21") == Trace("delivered", [])
    assert trace(office(), "laptop", "10.0.30.9") == Trace("delivered", ["r1", "r2"])


def test_a_router_can_be_the_destination():
    assert trace(office(), "laptop", "10.0.0.2") == Trace("delivered", ["r1", "r2"])
    assert trace(office(), "laptop", "10.0.10.1") == Trace("delivered", ["r1"])
    assert trace(office(), "laptop", "10.0.20.1") == Trace("delivered", ["r1"])


def test_nobody_home():
    assert trace(office(), "laptop", "10.0.10.77") == Trace("host unreachable", [])
    assert trace(office(), "laptop", "10.0.30.77") == Trace("host unreachable", ["r1", "r2"])
    assert trace(office(laptop=Host("10.0.10.20/24", "10.0.10.99")), "laptop", "10.0.20.5") == Trace("host unreachable", [])


def test_no_route():
    assert trace(office(), "laptop", "8.8.8.8") == Trace("no route", ["r1", "r2"])
    assert trace(office(laptop=Host("10.0.10.20/24")), "laptop", "10.0.20.5") == Trace("no route", [])


def test_a_loop_ends_when_the_ttl_does():
    looped = office(r2=Router(("10.0.30.1/24", "10.0.0.2/30"), {"0.0.0.0/0": "10.0.0.1"}))
    assert trace(looped, "laptop", "8.8.8.8", ttl=4) == Trace("ttl exceeded", ["r1", "r2", "r1", "r2"])


def test_the_ttl_is_how_traceroute_finds_each_hop():
    assert trace(office(), "laptop", "10.0.30.9", ttl=1) == Trace("ttl exceeded", ["r1"])
    assert trace(office(), "laptop", "10.0.30.9", ttl=2) == Trace("ttl exceeded", ["r1", "r2"])
    assert trace(office(), "laptop", "10.0.30.9", ttl=3).outcome == "delivered"
    assert trace(office(), "laptop", "10.0.10.1", ttl=1).outcome == "delivered"


def test_diagnose_a_healthy_pair():
    assert diagnose(office(), "laptop", "camera") == "ok"
    assert diagnose(office(), "laptop", "desk") == "ok"


def test_diagnose_finds_the_missing_return_route():
    broken = office(r2=Router(("10.0.30.1/24", "10.0.0.2/30"), {"10.0.20.0/24": "10.0.0.1"}))
    assert diagnose(broken, "laptop", "camera") == "return: no route at r2"
    assert diagnose(broken, "camera", "laptop") == "forward: no route at r2"


def test_diagnose_names_the_host_when_no_router_was_reached():
    broken = office(printer=Host("10.0.20.5/24"))
    assert diagnose(broken, "laptop", "printer") == "return: no route at printer"




def test_a_wrong_mask_breaks_only_the_way_back():
    wrong = office(printer=Host("10.0.20.5/16", "10.0.20.1"))
    assert trace(wrong, "laptop", "10.0.20.5").outcome == "delivered"
    assert diagnose(wrong, "laptop", "printer") == "return: host unreachable at printer"


def test_a_route_to_a_next_hop_that_is_not_on_any_link():
    broken = office(r1=Router(("10.0.10.1/24", "10.0.20.1/24", "10.0.0.1/30"), {"10.0.30.0/24": "172.16.0.1"}))
    assert trace(broken, "laptop", "10.0.30.9") == Trace("host unreachable", ["r1"])
