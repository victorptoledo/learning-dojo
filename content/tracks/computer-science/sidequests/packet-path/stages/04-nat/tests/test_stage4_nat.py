"""Stage 4 contract: a NAT that maps private endpoints to public ports, filters inbound traffic and forgets idle flows."""

import pytest

from net import Nat


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def nat(clock):
    return Nat("198.51.100.1", clock, ports=range(40000, 40003), timeout=60.0)


def test_a_new_flow_gets_the_lowest_free_port(nat):
    assert nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53) == ("198.51.100.1", 40000)
    assert nat.outbound("udp", "192.168.1.11", 5000, "8.8.8.8", 53) == ("198.51.100.1", 40001)
    assert nat.active() == 2


def test_the_same_private_endpoint_keeps_its_port_whoever_it_talks_to(nat):
    first = nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)
    second = nat.outbound("udp", "192.168.1.10", 5000, "1.1.1.1", 53)
    assert first == second
    assert nat.active() == 1


def test_protocols_have_their_own_ports(nat):
    assert nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)[1] == 40000
    assert nat.outbound("tcp", "192.168.1.10", 5000, "8.8.8.8", 53)[1] == 40000
    assert nat.active() == 2


def test_replies_from_a_peer_reach_the_private_endpoint(nat):
    nat.outbound("tcp", "192.168.1.10", 51000, "93.184.216.34", 443)
    assert nat.inbound("tcp", "93.184.216.34", 443, 40000) == ("192.168.1.10", 51000)


def test_strangers_and_other_ports_of_the_peer_are_filtered(nat):
    nat.outbound("tcp", "192.168.1.10", 51000, "93.184.216.34", 443)
    assert nat.inbound("tcp", "203.0.113.66", 443, 40000) is None
    assert nat.inbound("tcp", "93.184.216.34", 8443, 40000) is None
    assert nat.inbound("udp", "93.184.216.34", 443, 40000) is None
    assert nat.inbound("tcp", "93.184.216.34", 443, 40001) is None


def test_an_idle_mapping_expires_after_the_timeout(nat, clock):
    nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)
    clock.now += 59.9
    assert nat.active() == 1
    clock.now += 0.1
    assert nat.active() == 0
    assert nat.inbound("udp", "8.8.8.8", 53, 40000) is None


def test_traffic_in_either_direction_keeps_a_mapping_alive(nat, clock):
    nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)
    for _ in range(5):
        clock.now += 50
        assert nat.inbound("udp", "8.8.8.8", 53, 40000) == ("192.168.1.10", 5000)
    clock.now += 50
    nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)
    clock.now += 59
    assert nat.active() == 1


def test_an_expired_mapping_frees_its_port_for_a_new_flow(nat, clock):
    nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)
    nat.outbound("udp", "192.168.1.11", 5000, "8.8.8.8", 53)
    clock.now += 61
    assert nat.outbound("udp", "192.168.1.12", 7000, "8.8.8.8", 53)[1] == 40000
    assert nat.inbound("udp", "8.8.8.8", 53, 40000) == ("192.168.1.12", 7000)


def test_when_every_port_is_taken_a_new_flow_is_refused(nat, clock):
    for host in range(10, 13):
        nat.outbound("udp", f"192.168.1.{host}", 5000, "8.8.8.8", 53)
    with pytest.raises(ValueError) as error:
        nat.outbound("udp", "192.168.1.99", 5000, "8.8.8.8", 53)
    assert str(error.value) == "no free port"
    nat.outbound("udp", "192.168.1.10", 5000, "8.8.8.8", 53)  # an existing flow still works
    clock.now += 60
    assert nat.outbound("udp", "192.168.1.99", 5000, "8.8.8.8", 53)[1] == 40000
