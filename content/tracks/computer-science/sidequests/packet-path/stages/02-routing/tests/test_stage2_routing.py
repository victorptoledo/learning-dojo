"""Stage 2 contract: longest prefix match, and forwarding that decrements the TTL and fixes the checksum."""

import pytest

from net import Dropped, Forwarded, IPv4, Route, RoutingTable, build_ipv4, checksum, forward, parse_ipv4


@pytest.fixture
def table():
    routes = RoutingTable()
    routes.add("0.0.0.0/0", "203.0.113.1", "wan")
    routes.add("10.0.0.0/8", "10.255.0.1", "core")
    routes.add("10.1.0.0/16", None, "lan1")
    routes.add("10.1.2.0/24", "10.1.0.254", "lan1")
    routes.add("10.1.2.128/25", None, "lab")
    return routes


@pytest.mark.parametrize(
    ("address", "network"),
    [
        ("10.1.2.200", "10.1.2.128/25"),
        ("10.1.2.127", "10.1.2.0/24"),
        ("10.1.3.4", "10.1.0.0/16"),
        ("10.200.0.1", "10.0.0.0/8"),
        ("8.8.8.8", "0.0.0.0/0"),
    ],
)
def test_the_longest_matching_prefix_wins(table, address, network):
    assert table.lookup(address).network == network


def test_the_order_routes_were_added_does_not_matter():
    routes = RoutingTable()
    routes.add("10.1.2.0/24", None, "small")
    routes.add("10.0.0.0/8", None, "big")
    assert routes.lookup("10.1.2.3") == Route("10.1.2.0/24", None, "small")


def test_no_matching_route_is_none():
    routes = RoutingTable()
    routes.add("192.168.0.0/16", None, "lan")
    assert routes.lookup("10.0.0.1") is None


def test_adding_the_same_network_again_replaces_it():
    routes = RoutingTable()
    routes.add("10.0.0.0/8", "10.0.0.1", "a")
    routes.add("10.0.0.0/8", "10.0.0.2", "b")
    assert routes.lookup("10.9.9.9") == Route("10.0.0.0/8", "10.0.0.2", "b")


@pytest.mark.parametrize("bad", [("10.1.2.3/24", None), ("10.0.0.0/33", None), ("nonsense", None), ("10.0.0.0/8", "x")])
def test_bad_routes_are_refused(bad):
    with pytest.raises(ValueError):
        RoutingTable().add(bad[0], bad[1], "eth0")


def packet_to(dst, ttl=64):
    return build_ipv4(IPv4("192.0.2.10", dst, protocol=17, ttl=ttl, payload=b"payload", identification=9))


def test_forwarding_decrements_the_ttl_and_keeps_the_header_valid(table):
    result = forward(table, packet_to("10.1.2.5"))
    assert isinstance(result, Forwarded)
    assert (result.interface, result.next_hop) == ("lan1", "10.1.0.254")
    parsed = parse_ipv4(result.packet)
    assert parsed == IPv4("192.0.2.10", "10.1.2.5", protocol=17, ttl=63, payload=b"payload", identification=9)
    assert checksum(result.packet[:20]) == 0


def test_a_directly_connected_network_delivers_to_the_destination_itself(table):
    result = forward(table, packet_to("10.1.9.9"))
    assert (result.interface, result.next_hop) == ("lan1", "10.1.9.9")


def test_options_survive_forwarding(table):
    options = b"\x01\x01\x01\x00"
    header = bytearray(b"\x46\x00\x00\x1a\x00\x01\x00\x00\x05\x11\x00\x00" + bytes([192, 0, 2, 1, 8, 8, 4, 4]) + options)
    header[10:12] = checksum(bytes(header)).to_bytes(2, "big")
    packet = bytes(header) + b"dn"
    result = forward(table, packet)
    assert result.packet[20:24] == options
    assert result.packet[8] == 4
    assert checksum(result.packet[:24]) == 0
    assert result.packet[24:] == b"dn"


@pytest.mark.parametrize("ttl", [1, 0])
def test_a_packet_on_its_last_hop_is_dropped(table, ttl):
    assert forward(table, packet_to("10.1.2.5", ttl=ttl)) == Dropped("ttl exceeded")


def test_no_route_is_dropped():
    assert forward(RoutingTable(), packet_to("10.0.0.1")) == Dropped("no route")


def test_a_malformed_packet_is_dropped_with_the_reason(table):
    broken = bytearray(packet_to("10.1.2.5"))
    broken[8] = 99
    assert forward(table, bytes(broken)) == Dropped("malformed: bad checksum")
    assert forward(table, b"\x45\x00") == Dropped("malformed: too short")
