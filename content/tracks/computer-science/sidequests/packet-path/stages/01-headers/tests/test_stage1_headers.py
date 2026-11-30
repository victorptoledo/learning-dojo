"""Stage 1 contract: the internet checksum, and IPv4 headers parsed, checked and built."""

import pytest

from net import IPv4, build_ipv4, checksum, parse_ipv4

# The worked example of the IPv4 header checksum: 192.168.0.1 -> 192.168.0.199, checksum field zeroed
CLASSIC = bytes.fromhex("450000730000400040110000c0a80001c0a800c7")


def test_the_checksum_of_the_classic_header_is_b861():
    assert checksum(CLASSIC) == 0xB861


def test_a_header_with_its_checksum_in_place_sums_to_zero():
    filled = CLASSIC[:10] + (0xB861).to_bytes(2, "big") + CLASSIC[12:]
    assert checksum(filled) == 0


def test_an_odd_length_is_padded_with_a_zero_byte():
    assert checksum(b"\x01") == checksum(b"\x01\x00")
    assert checksum(b"") == 0xFFFF


def test_carries_are_folded_back_in():
    assert checksum(b"\xff\xff\xff\xff\x00\x02") == 0xFFFD


def test_build_writes_a_twenty_byte_header_in_network_order():
    packet = build_ipv4(IPv4("10.0.0.1", "192.168.1.20", protocol=17, ttl=64, payload=b"hello", identification=0x1C46))
    assert packet[:12].hex() == "450000191c4600004011" + packet[10:12].hex()
    assert packet[12:20] == bytes([10, 0, 0, 1, 192, 168, 1, 20])
    assert packet[20:] == b"hello"
    assert checksum(packet[:20]) == 0


def test_parse_reads_back_what_build_wrote():
    original = IPv4("203.0.113.9", "198.51.100.7", protocol=6, ttl=3, payload=bytes(range(40)), identification=77)
    assert parse_ipv4(build_ipv4(original)) == original


def test_options_are_skipped_and_trailing_padding_ignored():
    options = b"\x01\x01\x01\x00"  # NOP, NOP, NOP, end of options
    header = bytearray(b"\x46\x00\x00\x1b\x00\x07\x00\x00\x40\x01\x00\x00" + bytes([10, 0, 0, 1, 10, 0, 0, 2]) + options)
    header[10:12] = checksum(bytes(header)).to_bytes(2, "big")
    packet = bytes(header) + b"ping" + b"\0" * 9  # total length says 27; the frame was padded
    parsed = parse_ipv4(packet)
    assert parsed.payload == b"pin"
    assert (parsed.src, parsed.dst, parsed.protocol, parsed.ttl, parsed.identification) == ("10.0.0.1", "10.0.0.2", 1, 64, 7)


def corrupt(packet, index, value):
    changed = bytearray(packet)
    changed[index] = value
    return bytes(changed)


GOOD = build_ipv4(IPv4("10.0.0.1", "10.0.0.2", protocol=17, ttl=64, payload=b"data"))


@pytest.mark.parametrize(
    ("packet", "message"),
    [
        (GOOD[:19], "too short"),
        (corrupt(GOOD, 0, 0x65), "not IPv4"),
        (corrupt(GOOD, 0, 0x44), "bad header length"),
        (corrupt(GOOD, 0, 0x4F), "bad header length"),
        (corrupt(GOOD, 3, 0x40), "bad total length"),
        (corrupt(GOOD, 3, 0x10), "bad total length"),
        (corrupt(GOOD, 8, 63), "bad checksum"),
    ],
)
def test_broken_packets_say_what_is_wrong(packet, message):
    with pytest.raises(ValueError) as error:
        parse_ipv4(packet)
    assert str(error.value) == message
