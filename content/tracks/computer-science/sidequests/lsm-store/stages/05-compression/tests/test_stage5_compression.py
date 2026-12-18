"""Stage 5 contract: LZ77-compressed blocks, and the amplification an LSM trades for fast writes."""

import random

import pytest

from lsm import (
    LSM,
    Table,
    build_table,
    lz77_compress,
    lz77_decompress,
    read_amplification,
    write_amplification,
)


def test_exact_tokens():
    assert lz77_compress(b"") == b""
    assert lz77_compress(b"ab") == b"\x00\x02ab"
    assert lz77_compress(b"abcabcabc") == b"\x00\x03abc\x01\x03\x06"
    assert lz77_compress(b"aaaaaaaa") == b"\x00\x01a\x01\x01\x07"


def test_round_trips():
    rng = random.Random(7)
    samples = [
        b"",
        b"a",
        b"hello hello hello",
        bytes(300),
        bytes(rng.randrange(4) for _ in range(2000)),
    ]
    samples += [bytes(rng.randrange(256) for _ in range(500))]
    for data in samples:
        assert lz77_decompress(lz77_compress(data)) == data


def test_matches_stay_inside_the_window():
    data = b"0123456789" + bytes(range(100, 200)) * 3 + b"0123456789"
    tokens = lz77_compress(data, window=255)
    assert lz77_decompress(tokens) == data
    assert (
        len(lz77_compress(b"abcd" + bytes(300) + b"abcd", window=16))
        > len(lz77_compress(b"abcd" + bytes(300) + b"abcd", window=400)) - 1
    )


def test_bad_input():
    with pytest.raises(ValueError):
        lz77_decompress(b"\x01\x05\x02")
    with pytest.raises(ValueError):
        lz77_decompress(b"\x07")


def test_tables_store_compressed_blocks():
    entries = [
        (f"user:{i:05}".encode(), i + 1, b'{"plan": "free", "country": "PT"}')
        for i in range(200)
    ]
    data = build_table(entries, block_size=256)
    raw = sum(len(k) + len(v) + 6 for k, _, v in entries)
    assert len(data) < raw * 0.6
    assert Table(data).scan() == entries


def test_write_amplification_grows_with_compaction():
    tree = LSM(memtable_limit=10)
    for i in range(100):
        tree.put(f"k{i:03}".encode(), bytes(30))
    tree.flush()
    once = write_amplification(tree)
    tree.compact()
    assert write_amplification(tree) > once
    assert write_amplification(LSM()) == 0.0


def test_read_amplification_counts_tables_per_get():
    tree = LSM(memtable_limit=5)
    for i in range(20):
        tree.put(f"k{i:02}".encode(), b"v")
    for i in range(20):
        tree.get(f"k{i:02}".encode())
    assert read_amplification(tree) == pytest.approx(tree.table_reads / 20, abs=0.01)
    assert 1.0 <= read_amplification(tree) <= 1.5
    assert read_amplification(LSM()) == 0.0
