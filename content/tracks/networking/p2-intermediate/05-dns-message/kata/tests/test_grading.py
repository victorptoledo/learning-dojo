import struct

import pytest
from dnsgen import name, pointer, record, response

from dnsmsg import Record, build_query, decode_name, encode_name, parse_response


@pytest.mark.parametrize(("text", "expected"), [
    ("www.example.com", b"\x03www\x07example\x03com\x00"),
    ("www.example.com.", b"\x03www\x07example\x03com\x00"),
    ("", b"\x00"), (".", b"\x00"),
    ("a" * 63 + ".b", b"\x3f" + b"a" * 63 + b"\x01b\x00"),
])
def test_encode_name(text, expected):
    assert encode_name(text) == expected


@pytest.mark.parametrize("text", ["a..b", ".a", "a" * 64, "caf\u00e9.com", ".".join(["a" * 60] * 5), ".."])
def test_names_that_cannot_be_encoded(text):
    with pytest.raises(ValueError):
        encode_name(text)


def test_the_longest_name():
    longest = ".".join(["a" * 63, "b" * 63, "c" * 63, "d" * 61])
    assert len(encode_name(longest)) == 255
    with pytest.raises(ValueError):
        encode_name(longest + "d")


def test_query_flags_and_types():
    assert build_query(1, "x.org", "AAAA", recursion=False)[2:4] == b"\x00\x00"
    assert build_query(1, "x.org", "AAAA")[-4:] == b"\x00\x1c\x00\x01"
    with pytest.raises(ValueError):
        build_query(1, "x.org", "LOC")


def test_decode_follows_pointers_and_returns_the_offset_after_them():
    message = b"\x07example\x03COM\x00" + b"\x03www" + pointer(0) + b"rest"
    assert decode_name(message, 0) == ("example.com", 13)
    assert decode_name(message, 13) == ("www.example.com", 19)


def test_a_pointer_to_a_pointer():
    message = b"\x03com\x00" + b"\x07example" + pointer(0) + b"\x03www" + pointer(5) + pointer(15)
    assert decode_name(message, 15) == ("www.example.com", 21)
    assert decode_name(message, 21) == ("www.example.com", 23)


def test_the_root():
    assert decode_name(b"\x00", 0) == (".", 1)


@pytest.mark.parametrize("message", [
    pointer(0), b"\x01a" + pointer(2), b"\x01a" + pointer(9), b"\x05ab", b"\x01a", b"", b"\x40" + b"a" * 64 + b"\x00",
    b"\x80\x00", b"\xc0",
])
def test_hostile_names(message):
    with pytest.raises(ValueError):
        decode_name(message, 0)


def test_two_names_pointing_at_each_other():
    with pytest.raises(ValueError):
        decode_name(b"\x01a" + pointer(4) + b"\x01b" + pointer(0), 4)


def test_a_chain_with_compressed_owners():
    www = pointer(12)
    message = response("www.example.com", "A", [
        record(www, "CNAME", 60, b"\x03cdn" + pointer(16)),
        record(b"\x03cdn" + pointer(16), "A", 30, "192.0.2.7"),
        record(b"\x03cdn" + pointer(16), "AAAA", 30, "2001:db8::7"),
    ])
    assert parse_response(message).answers == [
        Record("www.example.com", "CNAME", 60, "cdn.example.com"),
        Record("cdn.example.com", "A", 30, "192.0.2.7"),
        Record("cdn.example.com", "AAAA", 30, "2001:db8::7"),
    ]


def test_mail_text_and_unknown_types():
    owner = pointer(12)
    long_text = "v=DKIM1; p=" + "A" * 400
    unknown = owner + struct.pack("!HHIH", 99, 1, 5, 2) + b"\xbe\xef"
    message = response("example.com", "MX", [
        record(owner, "MX", 3600, struct.pack("!H", 10) + b"\x04mail" + pointer(12)),
        record(owner, "TXT", 3600, long_text),
        unknown,
    ])
    assert parse_response(message).answers == [
        Record("example.com", "MX", 3600, "10 mail.example.com"),
        Record("example.com", "TXT", 3600, long_text),
        Record("example.com", "TYPE99", 5, "beef"),
    ]


def test_flags_and_rcodes():
    seen = parse_response(response("nope.example.com", "A", [], id=7, flags=0x8583))
    assert (seen.id, seen.rcode, seen.authoritative, seen.truncated, seen.answers) == (7, "NXDOMAIN", True, False, [])
    assert parse_response(response("x.org", "A", [], flags=0x8380)).truncated is True
    assert parse_response(response("x.org", "A", [], flags=0x8189)).rcode == "RCODE9"
    assert parse_response(response("x.org", "A", [], flags=0x8182)).rcode == "SERVFAIL"


def test_a_referral_lists_name_servers_in_the_authority_section():
    message = response("www.example.com", "A", [record(name("example.com"), "NS", 172800, "ns1.example.net")],
                       flags=0x8000, authority=1)
    seen = parse_response(message)
    assert seen.answers == []
    assert seen.authority == [Record("example.com", "NS", 172800, "ns1.example.net")]


def test_a_query_is_not_a_response():
    with pytest.raises(ValueError):
        parse_response(build_query(1, "example.com", "A"))


def test_any_cut_message_is_refused():
    message = response("example.com", "A", [record(pointer(12), "A", 300, "192.0.2.7")])
    for size in range(len(message)):
        with pytest.raises(ValueError):
            parse_response(message[:size])
