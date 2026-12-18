"""Stage 1 contract: an immutable sorted table with blocks, an index and a footer."""

import pytest

from lsm import MAGIC, Table, build_table, decode_varint, encode_varint


@pytest.mark.parametrize(
    ("n", "encoded"),
    [
        (0, b"\x00"),
        (1, b"\x01"),
        (127, b"\x7f"),
        (128, b"\x80\x01"),
        (300, b"\xac\x02"),
        (16384, b"\x80\x80\x01"),
    ],
)
def test_varints(n, encoded):
    assert encode_varint(n) == encoded
    assert decode_varint(b"xx" + encoded + b"yy", 2) == (n, 2 + len(encoded))


def test_bad_varints():
    with pytest.raises(ValueError):
        encode_varint(-1)
    with pytest.raises(ValueError):
        decode_varint(b"\x80\x80", 0)


def fruit(n=40):
    return [(f"fruit-{i:03}".encode(), i + 1, f"value {i}".encode()) for i in range(n)]


def test_a_table_round_trips_in_key_order():
    entries = fruit()
    table = Table(build_table(list(reversed(entries))))
    assert table.scan() == entries
    assert table.blocks > 1


def test_the_footer_ends_with_the_magic_and_points_at_the_index():
    data = build_table(fruit(3))
    assert data[-4:] == MAGIC
    index_offset = int.from_bytes(data[-12:-4], "big")
    assert decode_varint(data, index_offset)[0] == Table(data).blocks
    with pytest.raises(ValueError):
        Table(data[:-1] + b"X")
    with pytest.raises(ValueError):
        Table(b"short")


def test_get_reads_one_block():
    table = Table(build_table(fruit(), block_size=64))
    assert table.get(b"fruit-017") == (18, b"value 17")
    assert table.reads == 1
    assert table.get(b"fruit-999") is None
    assert table.get(b"aaa") is None
    assert table.reads <= 2


def test_tombstones_and_versions():
    entries = [(b"k", 1, b"old"), (b"k", 5, None), (b"k", 3, b"mid"), (b"a", 2, b"x")]
    table = Table(build_table(entries, block_size=8))
    assert table.versions(b"k") == [(5, None), (3, b"mid"), (1, b"old")]
    assert table.get(b"k") == (5, None)
    assert table.scan() == [
        (b"a", 2, b"x"),
        (b"k", 5, None),
        (b"k", 3, b"mid"),
        (b"k", 1, b"old"),
    ]


def test_versions_of_a_key_spread_over_several_blocks():
    entries = [(b"m", seq, bytes(20)) for seq in range(1, 7)] + [
        (b"a", 9, b"1"),
        (b"z", 8, b"2"),
    ]
    table = Table(build_table(entries, block_size=16))
    assert [seq for seq, _ in table.versions(b"m")] == [6, 5, 4, 3, 2, 1]


def test_an_empty_table():
    table = Table(build_table([]))
    assert (table.blocks, table.scan(), table.get(b"x")) == (0, [], None)
