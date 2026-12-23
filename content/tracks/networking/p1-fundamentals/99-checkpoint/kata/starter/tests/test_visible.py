from office import Frame, Host, Network, Router, Switch, first_hop, trace


def test_a_switch_floods_until_it_learns():
    switch = Switch({"p1": 10, "p2": 10, "p3": 10})
    assert switch.receive("p1", Frame("aa", "bb")) == ["p2", "p3"]
    assert switch.receive("p2", Frame("bb", "aa")) == ["p1"]


def test_the_first_hop_is_local_or_the_gateway():
    laptop = Host("10.0.10.20/24", "10.0.10.1")
    assert first_hop(laptop, "10.0.10.99") == "10.0.10.99"
    assert first_hop(laptop, "10.0.20.5") == "10.0.10.1"


def test_one_router_between_two_networks():
    network = Network(
        {"laptop": Host("10.0.10.20/24", "10.0.10.1"), "printer": Host("10.0.20.5/24", "10.0.20.1")},
        {"r1": Router(("10.0.10.1/24", "10.0.20.1/24"))},
    )
    assert trace(network, "laptop", "10.0.20.5").hops == ["r1"]
