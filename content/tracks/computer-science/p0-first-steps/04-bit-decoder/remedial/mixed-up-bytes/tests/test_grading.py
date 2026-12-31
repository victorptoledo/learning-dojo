from pathlib import Path

import pytest

import mixed
from mixed import dump, parse, read_uint, swap, write_uint


def test_reading_in_both_orders():
    assert read_uint(b"\x12\x34\x56\x78", "big") == 0x12345678
    assert read_uint(b"\x12\x34\x56\x78", "little") == 0x78563412
    assert read_uint(b"\x00\x00\x01", "big") == 1
    assert read_uint(b"", "little") == 0
    with pytest.raises(ValueError):
        read_uint(b"\x01", "middle")


def test_writing_is_the_way_back():
    assert write_uint(0x1234, 4, "big") == b"\x00\x00\x12\x34"
    assert write_uint(0x1234, 4, "little") == b"\x34\x12\x00\x00"
    for number in (0, 1, 255, 256, 65_535, 2**63):
        for order in ("big", "little"):
            assert read_uint(write_uint(number, 8, order), order) == number


def test_numbers_that_do_not_fit():
    assert write_uint(65_535, 2, "big") == b"\xff\xff"
    for number, size in [(65_536, 2), (-1, 2), (1, 0)]:
        with pytest.raises(OverflowError):
            write_uint(number, size, "big")


def test_the_wrong_order():
    assert swap(0x12345678, 4) == 0x78563412
    assert swap(swap(123_456, 4), 4) == 123_456
    assert swap(1, 4) == 2**24


def test_a_dump():
    assert dump(b"") == ""
    assert dump(b"SENS\x00\x15\n\xffok") == (
        "0000  53 45 4e 53 00 15 0a ff  SENS....\n0008  6f 6b                    ok"
    )
    assert dump(b" ~\x7f").endswith("  20 7e 7f                  ~."[2:])
    assert dump(bytes(300)).splitlines()[-1].startswith("0128  00 00 00 00 ")


def test_the_mark_tells_the_order():
    assert parse(b"SENS\x01\x02\x00\x02\x00\x15\x01\x00") == {"values": [21, 256], "order": "big"}
    assert parse(b"SENS\x02\x01\x02\x00\x15\x00\x00\x01") == {"values": [21, 256], "order": "little"}
    assert parse(b"SENS\x01\x02\x00\x00") == {"values": [], "order": "big"}


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"SENX\x01\x02\x00\x00",
        b"SENS\x01\x01\x00\x00",
        b"SENS\x01\x02",
        b"SENS\x01\x02\x00",
        b"SENS\x01\x02\x00\x02\x00\x15",
        b"SENS\x01\x02\x00\x01\x00\x15\x00",
    ],
)
def test_broken_files(data):
    with pytest.raises(ValueError):
        parse(data)


def test_only_bit_operations():
    assert read_uint(b"\x01\x00", "big") == 256
    code = Path(mixed.__file__).read_text()
    for tool in ("struct", "from_bytes", "to_bytes", ".hex("):
        assert tool not in code, f"do it without {tool}"
