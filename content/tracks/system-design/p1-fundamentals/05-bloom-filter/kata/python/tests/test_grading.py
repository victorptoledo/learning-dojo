import sys

import pytest
from bloom_filter import BloomFilter
from hashing import hash128


def filled(items: int = 10_000) -> BloomFilter:
    bloom = BloomFilter.for_capacity(10_000, 0.01)
    for i in range(items):
        bloom.add(f"in-{i}")
    return bloom


def test_the_bits_set_are_the_double_hashing_positions():
    bloom = BloomFilter(1000, 3)
    bloom.add("x")
    h1, h2 = hash128("x")
    positions = {(h1 + i * h2) % 1000 for i in range(3)}
    assert bloom.bits_set() == len(positions)
    assert bloom.items_added() == 1
    assert bloom.might_contain("x")
    for i in range(3000):
        a, b = hash128(f"probe-{i}")
        expected = {(a + j * b) % 1000 for j in range(3)} <= positions
        assert bloom.might_contain(f"probe-{i}") == expected


def test_there_are_no_false_negatives():
    bloom = filled()
    missing = [i for i in range(10_000) if not bloom.might_contain(f"in-{i}")]
    assert missing == []


def test_the_false_positive_rate_stays_close_to_the_target():
    bloom = filled()
    rate = sum(bloom.might_contain(f"out-{i}") for i in range(100_000)) / 100_000
    assert rate < 0.02
    assert rate > 0.002, "the filter is far bigger or uses other positions"


def test_capacity_sizing_follows_the_formulas():
    for items, rate, bits, hashes in [
        (1000, 0.01, 9586, 7),
        (1000, 0.001, 14378, 10),
        (1, 0.5, 2, 1),
    ]:
        bloom = BloomFilter.for_capacity(items, rate)
        assert (bloom.bit_count(), bloom.hash_count()) == (bits, hashes)


def test_the_expected_rate_grows_with_the_items():
    bloom = BloomFilter.for_capacity(1000, 0.01)
    assert bloom.expected_false_positive_rate() == 0
    for i in range(1000):
        bloom.add(f"item-{i}")
    assert 0.008 < bloom.expected_false_positive_rate() < 0.012, "expected about 1 %"
    for i in range(1000, 3000):
        bloom.add(f"item-{i}")
    assert bloom.expected_false_positive_rate() > 0.1, "an overfilled filter degrades"
    assert bloom.items_added() == 3000


def test_adding_the_same_item_again_sets_no_new_bits():
    bloom = BloomFilter(4096, 5)
    bloom.add("same")
    bits = bloom.bits_set()
    bloom.add("same")
    assert bloom.bits_set() == bits
    assert bloom.items_added() == 2
    assert not BloomFilter(4096, 5).might_contain("same")


def test_the_array_holds_bits_not_booleans():
    bloom = BloomFilter(8_000_000, 3)
    held = sum(sys.getsizeof(value) for value in vars(bloom).values())
    assert held < 2_000_000, "8,000,000 bits fit in one million bytes: use a bytearray"


def test_impossible_filters_are_refused():
    for arguments in [(0, 3), (100, 0)]:
        with pytest.raises(ValueError):
            BloomFilter(*arguments)
    for arguments in [(0, 0.01), (100, 0), (100, 1), (2**60, 0.01)]:
        with pytest.raises(ValueError):
            BloomFilter.for_capacity(*arguments)
