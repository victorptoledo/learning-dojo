from ipaddress import IPv4Address

import pytest
from dhcp import ANY, DNS, HOSTNAME, PARAMETERS, TYPE, Message, decode, encode

MAC = "02:00:5e:10:00:0a"
HEX_HEADER = (
    "01010600" "3903f326" "00058000" "0a000007" "00000000" "00000000" "0a000001"
    "02005e10000a" + "00" * 10 + "00" * 192 + "63825363"
)  # fmt: skip


def test_the_header_byte_by_byte():
    message = Message(
        1, 0x3903F326, MAC, {TYPE: b"\x01", HOSTNAME: b"laptop"},
        ciaddr=IPv4Address("10.0.0.7"), giaddr=IPv4Address("10.0.0.1"), broadcast=True, secs=5,
    )  # fmt: skip
    data = encode(message)
    assert data[:240].hex() == HEX_HEADER
    assert data[240:252] == b"\x35\x01\x01\x0c\x06laptop\xff"
    assert len(data) == 300
    assert not any(data[252:])


def test_round_trip():
    message = Message(
        2, 7, MAC, {TYPE: b"\x05", DNS: bytes(8)}, yiaddr=IPv4Address("10.0.0.9"),
        siaddr=IPv4Address("10.0.0.2"), hops=3,
    )  # fmt: skip
    assert decode(encode(message)) == message


def test_decode_reads_padding_and_other_flags():
    data = bytearray.fromhex(HEX_HEADER + "0000350101" + "00" + "370201 03".replace(" ", "") + "ff0c")
    data[11] = 0x01
    message = decode(bytes(data))
    assert message.options == {TYPE: b"\x01", PARAMETERS: b"\x01\x03"}
    assert message.broadcast is True
    assert (message.mac, message.xid, message.secs) == (MAC, 0x3903F326, 5)
    assert message.yiaddr == ANY


def test_long_options_are_split_and_joined():
    message = Message(1, 1, MAC, {TYPE: b"\x01", 43: bytes(range(256)) * 2, 12: b""})
    data = encode(message)
    assert data[243:245] == bytes([43, 255])
    assert data[500:502] == bytes([43, 255])
    assert decode(data) == message


@pytest.mark.parametrize("code", [0, 255, 300, -1])
def test_codes_that_do_not_exist(code):
    with pytest.raises(ValueError):
        encode(Message(1, 1, MAC, {code: b"x"}))


GOOD = bytes.fromhex(HEX_HEADER + "350101ff")


@pytest.mark.parametrize(
    "data",
    [
        b"",
        GOOD[:200],
        GOOD[:239],
        GOOD[:236] + b"abcd" + GOOD[240:],
        b"\x03" + GOOD[1:],
        GOOD[:1] + b"\x06" + GOOD[2:],
        GOOD[:2] + b"\x08" + GOOD[3:],
        GOOD[:240],
        GOOD[:-1],
        GOOD[:240] + b"\x35",
        GOOD[:240] + b"\x35\x05\x01\xff",
    ],
)
def test_bad_messages(data):
    with pytest.raises(ValueError):
        decode(data)


def test_every_cut_is_a_value_error():
    data = encode(Message(1, 1, MAC, {TYPE: b"\x01", HOSTNAME: b"laptop"}))[:252]
    for size in range(len(data) - 1):
        with pytest.raises(ValueError):
            decode(data[:size])
