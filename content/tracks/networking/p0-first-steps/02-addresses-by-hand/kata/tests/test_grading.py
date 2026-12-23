from pathlib import Path

import pytest

import addresses
from addresses import format_ipv4, format_mac, kind, parse_ipv4, parse_mac


def test_ipv4_edges():
    assert parse_ipv4("0.0.0.0") == 0
    assert parse_ipv4("255.255.255.255") == 2**32 - 1
    assert parse_ipv4("1.2.3.4") == 0x01020304


@pytest.mark.parametrize("text", ["0.0.0.0", "10.0.0.1", "172.31.255.254", "255.255.255.255"])
def test_ipv4_round_trip(text):
    assert format_ipv4(parse_ipv4(text)) == text


@pytest.mark.parametrize("text", [
    "", "1.2.3", "1.2.3.4.5", "256.1.1.1", "1.2.3.-4", "1.2.3.+4", " 1.2.3.4", "1.2.3.4 ",
    "1..2.3", "a.b.c.d", "010.0.0.1", "1.2.3.00", "0x0a.0.0.1", "1.2.3.\u0664", "1.2.3.\u00b2",
])
def test_anything_but_the_strict_form_is_refused(text):
    with pytest.raises(ValueError):
        parse_ipv4(text)


@pytest.mark.parametrize("value", [-1, 2**32])
def test_values_that_do_not_fit_in_32_bits(value):
    with pytest.raises(ValueError):
        format_ipv4(value)


def test_mac_both_separators_and_cases():
    expected = 0x3C22FB129A01
    assert parse_mac("3c:22:fb:12:9a:01") == expected
    assert parse_mac("3C-22-FB-12-9A-01") == expected
    assert format_mac(expected) == "3c:22:fb:12:9a:01"


def test_small_macs_keep_their_zeros():
    assert format_mac(1) == "00:00:00:00:00:01"
    assert format_mac(2**48 - 1) == "ff:ff:ff:ff:ff:ff"


@pytest.mark.parametrize("text", [
    "", "3c:22:fb:12:9a", "3c:22:fb:12:9a:01:02", "3c:22:fb:12:9a:1", "3c:22:fb-12:9a:01",
    "3g:22:fb:12:9a:01", "3c22fb129a01", "+c:22:fb:12:9a:01", " c:22:fb:12:9a:01",
])
def test_bad_macs(text):
    with pytest.raises(ValueError):
        parse_mac(text)


@pytest.mark.parametrize("value", [-1, 2**48])
def test_values_that_do_not_fit_in_48_bits(value):
    with pytest.raises(ValueError):
        format_mac(value)


@pytest.mark.parametrize(("text", "expected"), [
    ("255.255.255.255", "broadcast"), ("127.0.0.1", "loopback"), ("127.255.0.9", "loopback"),
    ("10.255.255.255", "private"), ("11.0.0.0", "public"), ("172.15.255.255", "public"),
    ("172.16.0.0", "private"), ("172.31.255.255", "private"), ("172.32.0.0", "public"),
    ("192.168.255.1", "private"), ("192.169.0.1", "public"), ("169.254.10.10", "link-local"),
    ("100.63.255.255", "public"), ("100.64.0.1", "shared"), ("100.127.255.255", "shared"),
    ("100.128.0.0", "public"), ("224.0.0.251", "multicast"), ("239.255.255.255", "multicast"),
    ("240.0.0.1", "public"), ("223.255.255.255", "public"),
])
def test_kind_at_the_edges_of_each_block(text, expected):
    assert kind(text) == expected


def test_kind_refuses_what_is_not_an_address():
    with pytest.raises(ValueError):
        kind("300.1.1.1")


def test_the_work_is_done_by_hand():
    source = Path(addresses.__file__).read_text(encoding="utf-8")
    assert "import ipaddress" not in source and "from ipaddress" not in source
    assert "socket" not in source, "inet_aton does the work for you"
