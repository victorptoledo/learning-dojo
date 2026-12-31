import random
from ipaddress import IPv6Address

import pytest
from six import from_mac, kind, parse, short


@pytest.mark.parametrize("text", ["::", "::1", "1::", "1:2:3:4:5:6:7:8", "1:2:3:4:5:6:7::", "::2:3:4:5:6:7:8", "1::8", "ABCD::ef01", "::ffff:192.0.2.1", "1:2:3:4:5:6:1.2.3.4", "64:ff9b::0.0.0.0", "0:0:0:0:0:0:0:0"])
def test_correct_ways(text):
    assert parse(text) == int(IPv6Address(text))


@pytest.mark.parametrize(
    "text",
    ["", ":", ":::", "1", "1:2:3:4:5:6:7", "1:2:3:4:5:6:7:8:9", "1:2:3:4::5:6:7:8", "1::2::3", ":1::", "1:", "1:2:3:4:5:6:7:", ":1:2:3:4:5:6:7", "12345::", "g::", " ::1", "::1\n", "fe80::1%eth0", "::/64", "::1.2.3", "::1.2.3.256", "::1.2.3.04", "1.2.3.4::", "::1.2.3.4:5", "1:2:3:4:5:6:7:1.2.3.4", "+1::", "::0x1", "::٣"],
)
def test_wrong_ways(text):
    with pytest.raises(ValueError):
        parse(text)


@pytest.mark.parametrize(
    ("text", "right"),
    [
        ("0:0:0:0:0:0:0:0", "::"),
        ("0:0:0:0:0:0:0:1", "::1"),
        ("1:0:0:0:0:0:0:0", "1::"),
        ("2001:db8:0:1:1:1:1:1", "2001:db8:0:1:1:1:1:1"),
        ("2001:0:0:1:0:0:0:1", "2001:0:0:1::1"),
        ("2001:db8:0:0:1:0:0:1", "2001:db8::1:0:0:1"),
        ("0:1:0:1:0:1:0:1", "0:1:0:1:0:1:0:1"),
        ("0:0:1:0:0:0:0:00A0", "0:0:1::a0"),
    ],
)
def test_the_right_way(text, right):
    assert short(parse(text)) == right


def test_there_and_back():
    rng = random.Random(4)
    for _ in range(500):
        value = 0
        for _ in range(8):
            value = value << 16 | rng.choice([0, 0, 1, rng.getrandbits(16)])
        assert parse(short(value)) == value
        if value >> 32 not in (0, 0xFFFF):
            assert short(value) == str(IPv6Address(value))


def test_from_a_card():
    assert from_mac("fe80::/64", "00:1A:2b:00:00:01") == "fe80::21a:2bff:fe00:1"
    assert from_mac("fe80:0:0:0::/64", "ff:ff:ff:ff:ff:ff") == "fe80::fdff:ffff:feff:ffff"
    for prefix, mac in [("fe80::/65", "00:1a:2b:00:00:01"), ("fe80::1/64", "00:1a:2b:00:00:01"), ("fe80::", "00:1a:2b:00:00:01"), ("fe80::/64", "00-1a-2b-00-00-01"), ("fe80::/64", "00:1a:2b:00:00")]:
        with pytest.raises(ValueError):
            from_mac(prefix, mac)


@pytest.mark.parametrize(
    ("text", "name"),
    [
        ("::1", "loopback"),
        ("::", "unspecified"),
        ("::2", "reserved"),
        ("fe80::1", "link-local"),
        ("febf::1", "link-local"),
        ("fec0::1", "reserved"),
        ("fc00::1", "private"),
        ("fd12:3456::1", "private"),
        ("ff02::1", "multicast"),
        ("2001:db8:ffff::1", "documentation"),
        ("2001:db9::1", "global"),
        ("::ffff:10.0.0.1", "ipv4"),
        ("2a00::1", "global"),
        ("3fff::1", "global"),
        ("4000::1", "reserved"),
    ],
)
def test_what_kind(text, name):
    assert kind(text) == name
