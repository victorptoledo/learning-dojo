from dnsgen import name, record, response

from dnsmsg import Record, build_query, parse_response


def test_a_query_is_29_bytes():
    assert build_query(0x1234, "example.com", "A") == (
        b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00\x07example\x03com\x00\x00\x01\x00\x01"
    )


def test_one_address():
    message = response("example.com", "A", [record(name("example.com"), "A", 300, "192.0.2.7")])
    assert parse_response(message).answers == [Record("example.com", "A", 300, "192.0.2.7")]
