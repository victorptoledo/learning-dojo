import pytest
from nat import Nat, Packet

PUBLIC = "203.0.113.5"


class Home:
    def __init__(self, ports=range(100, 103), timeout=120):
        self.nat = Nat(PUBLIC, ports, timeout)

    def out(self, src, sport, dst="web", dport=443, now=0):
        """The public port, or None."""
        packet = self.nat.out(Packet(src, sport, dst, dport), now)
        if packet is None:
            return None
        assert (packet.src, packet.dst, packet.dport) == (PUBLIC, dst, dport)
        return packet.sport

    def back(self, port, src="web", sport=443, now=0, dst=PUBLIC):
        """Who gets the packet, or None."""
        packet = self.nat.back(Packet(src, sport, dst, port), now)
        if packet is None:
            return None
        assert (packet.src, packet.sport) == (src, sport)
        return packet.dst, packet.dport


def test_which_port():
    home = Home()
    assert home.out("a", 101) == 101
    assert home.out("b", 101) == 100
    assert home.out("a", 5000) == 102
    assert home.out("a", 101, "mail", 25) == 101
    assert home.out("c", 1) is None
    assert home.back(100) == ("b", 101)


def test_only_from_those_that_we_asked():
    home = Home()
    home.out("a", 100, "web", 443)
    assert home.back(100, "web", 80) is None
    assert home.back(100, "mail", 443) is None
    assert home.back(101) is None
    assert home.back(100, dst="203.0.113.6") is None
    home.out("a", 100, "mail", 443)
    assert home.back(100, "mail", 443) == home.back(100, "web", 443) == ("a", 100)


def test_time():
    home = Home(timeout=10)
    home.out("a", 100, now=0)
    assert home.back(100, now=9) == ("a", 100)
    assert home.back(100, now=18) == ("a", 100)
    assert home.back(100, now=28) is None
    assert home.out("b", 100, now=28) == 100
    assert home.back(100, now=29) == ("b", 100)


def test_a_refused_packet_is_no_use():
    home = Home(timeout=10)
    home.out("a", 100, now=0)
    assert home.back(100, "stranger", now=9) is None
    assert home.back(100, now=10) is None


def test_old_targets_are_forgotten():
    home = Home(timeout=10)
    home.out("a", 100, "old", now=0)
    home.out("a", 100, "web", now=10)
    assert home.back(100, "old", now=11) is None


def test_a_lost_packet_leaves_nothing():
    home = Home(range(100, 101), timeout=10)
    home.out("a", 1, now=0)
    assert home.out("b", 1, now=5) is None
    assert home.out("b", 1, now=10) == 100


def test_a_server_at_home():
    home = Home()
    home.nat.forward(80, "pi", 8080)
    assert home.back(80, "anybody", 999, now=10**6) == ("pi", 8080)
    assert home.out("pi", 8080, now=10**6) == 80
    with pytest.raises(ValueError):
        home.nat.forward(80, "other", 1)
    home.nat.forward(101, "nas", 5)
    assert home.out("a", 101, now=10**6) == 100
    with pytest.raises(ValueError):
        home.nat.forward(100, "nas", 6)


def test_a_device_that_becomes_a_server():
    home = Home()
    assert home.out("pi", 8080) == 100
    home.nat.forward(80, "pi", 8080)
    assert home.out("pi", 8080) == 80
    assert home.back(100) is None
    assert home.out("a", 100) == 100
