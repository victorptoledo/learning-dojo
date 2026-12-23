import pytest
from egress import (
    BAD_ADDRESS, DENIED, NO_AUTH, NO_METHOD, OK, PASSWORD, Request, SocksError, choose_method,
    encode_reply, parse_greeting, parse_password, parse_request,
)  # fmt: skip

V4 = bytes([5, 1, 0, 1, 192, 0, 2, 7, 1, 187])
NAME = bytes([5, 1, 0, 3, 11]) + b"Example.COM" + bytes([0, 80])
V6 = bytes([5, 1, 0, 4]) + bytes.fromhex("20010db8000000000000000000000001") + bytes([0, 22])


def test_greeting():
    assert parse_greeting(bytes([5, 2, 0, 2])) == ([0, 2], 4)
    assert parse_greeting(bytes([5, 1, 0]) + b"more") == ([0], 3)
    assert parse_greeting(bytes([5, 0])) == ([], 2)


def test_methods():
    assert choose_method([1, 0, 2], password=False) == NO_AUTH
    assert choose_method([0, 2], password=True) == PASSWORD
    assert choose_method([0], password=True) == NO_METHOD
    assert choose_method([2], password=False) == NO_METHOD
    assert choose_method([], password=False) == NO_METHOD


def test_password():
    data = bytes([1, 2]) + b"ci" + bytes([7]) + "pässwd".encode()
    assert parse_password(data + b"x") == (("ci", "pässwd"), len(data))
    assert parse_password(bytes([1, 0, 0])) == (("", ""), 3)


@pytest.mark.parametrize(
    ("data", "host", "port"),
    [(V4, "192.0.2.7", 443), (NAME, "example.com", 80), (V6, "2001:db8::1", 22)],
)
def test_request(data, host, port):
    assert parse_request(data) == (Request(1, host, port), len(data))
    assert parse_request(data + b"GET /") == (Request(1, host, port), len(data))
    assert parse_request(bytearray(data)) == (Request(1, host, port), len(data))


def test_other_commands_and_a_final_dot():
    data = bytes([5, 3, 0, 3, 4]) + b"a.b." + bytes([1, 0])
    assert parse_request(data) == (Request(3, "a.b", 256), len(data))


@pytest.mark.parametrize(
    ("parse", "data"),
    [
        (parse_greeting, bytes([5, 3, 0, 1, 2])),
        (parse_password, bytes([1, 2]) + b"ci" + bytes([3]) + b"abc"),
        (parse_request, V4), (parse_request, NAME), (parse_request, V6),
    ],
)  # fmt: skip
def test_every_incomplete_message_needs_more(parse, data):
    for size in range(len(data)):
        assert parse(data[:size]) is None
    assert parse(data)[1] == len(data)


@pytest.mark.parametrize(
    ("parse", "data"),
    [
        (parse_greeting, b"\x04"),
        (parse_greeting, b"GET / HTTP/1.1"),
        (parse_password, b"\x05"),
        (parse_password, bytes([1, 1, 0xFF, 0])),
        (parse_request, b"\x04"),
        (parse_request, bytes([5, 1, 0, 3, 0, 0, 80])),
        (parse_request, bytes([5, 1, 0, 3, 1]) + b"." + bytes([0, 80])),
        (parse_request, bytes([5, 1, 0, 3, 3]) + b"a b" + bytes([0, 80])),
        (parse_request, bytes([5, 1, 0, 3, 3]) + b"a\nb" + bytes([0, 80])),
        (parse_request, bytes([5, 1, 0, 3, 2, 0xC3, 0xA9, 0, 80])),
    ],
)
def test_bad_messages(parse, data):
    with pytest.raises(ValueError):
        parse(data)


def test_unknown_address_type():
    assert parse_request(bytes([5, 1, 0, 2])) is None
    with pytest.raises(SocksError) as error:
        parse_request(bytes([5, 1, 0, 2, 0]))
    assert error.value.code == BAD_ADDRESS


def test_replies():
    assert encode_reply(DENIED) == bytes([5, 2, 0, 1, 0, 0, 0, 0, 0, 0])
    assert encode_reply(OK, "192.0.2.7", 443) == b"\x05\0\0" + V4[3:]
    assert encode_reply(OK, "2001:db8::1", 22) == b"\x05\0\0" + V6[3:]
