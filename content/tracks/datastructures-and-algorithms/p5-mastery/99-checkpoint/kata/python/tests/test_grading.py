import random
from collections import Counter
from dataclasses import replace
from itertools import permutations

import pytest
from huffman import Archive, canonical_codes, code_lengths, decode, encode
from time_limit import time_limit

LIMIT = 6


def table(entries):
    """256 numbers, all 0 except these."""
    return [entries.get(symbol, 0) for symbol in range(256)]


def slow_lengths(frequencies):
    """Huffman by sorting every tree, by (weight, smallest symbol), before every merge."""
    trees = [(weight, [symbol]) for symbol, weight in enumerate(frequencies) if weight]
    lengths = Counter(symbol for _, [symbol] in trees if len(trees) == 1)
    while len(trees) > 1:
        trees.sort(key=lambda tree: (tree[0], min(tree[1])))
        (weight_a, a), (weight_b, b), *trees = trees
        lengths.update(a + b)
        trees.append((weight_a + weight_b, a + b))
    return table(lengths)


def random_frequencies(rng):
    used = rng.sample(range(256), rng.randint(1, rng.choice((6, 256))))
    return table({symbol: rng.randint(1, rng.choice((4, 1_000))) for symbol in used})


def words(lengths):
    """The code of each used symbol, as text."""
    codes = canonical_codes(lengths)
    return {s: f"{codes[s]:0{length}b}" for s, length in enumerate(lengths) if length}


def test_lengths_match_a_slow_huffman_with_the_same_tie_rule():
    rng = random.Random(1)
    for _ in range(200):
        frequencies = random_frequencies(rng)
        assert list(code_lengths(frequencies)) == slow_lengths(frequencies), frequencies
    assert list(code_lengths([7] * 256)) == [8] * 256
    assert list(code_lengths([0] * 256)) == [0] * 256


def test_ties_go_to_the_tree_with_the_smallest_symbol():
    # 10 and 20 merge first
    assert list(code_lengths(table({10: 1, 20: 1, 30: 1}))) == table({10: 2, 20: 2, 30: 1})
    # then {10, 20} weighs as much as 40, and holds a smaller symbol
    frequencies = table({10: 1, 20: 1, 30: 1, 40: 2})
    assert list(code_lengths(frequencies)) == slow_lengths(frequencies)


def test_canonical_codes_follow_length_then_symbol():
    # the example of RFC 1951
    lengths = table(dict(zip(b"ABCDEFGH", (3, 3, 3, 3, 3, 2, 4, 4), strict=True)))
    expected = ("010", "011", "100", "101", "110", "00", "1110", "1111")
    assert words(lengths) == dict(zip(b"ABCDEFGH", expected, strict=True))
    assert canonical_codes(lengths)[ord("Z")] == 0


def test_canonical_codes_are_prefix_free():
    rng = random.Random(2)
    for _ in range(100):
        codes = words(code_lengths(random_frequencies(rng))).values()
        ordered = sorted(codes)  # a prefix would come right before a longer code
        assert not any(b.startswith(a) for a, b in zip(ordered, ordered[1:], strict=False))


def test_bad_tables_are_refused():
    assert canonical_codes(table({5: 3}))[5] == 0  # an incomplete code is allowed
    for lengths in (table({1: 1, 2: 1, 3: 1}), table({0: -1}), [0] * 255):
        with pytest.raises(ValueError):
            canonical_codes(lengths)
    for frequencies in (table({3: -2}), [1] * 257, []):
        with pytest.raises(ValueError):
            code_lengths(frequencies)


def test_round_trips_with_an_optimal_number_of_bits():
    rng = random.Random(3)
    for _ in range(300):
        alphabet = rng.sample(range(256), rng.randint(1, rng.choice((3, 256))))
        data = bytes(rng.choices(alphabet, k=rng.randrange(300)))
        frequencies = table(Counter(data))
        pairs = zip(frequencies, slow_lengths(frequencies), strict=True)
        optimal = sum(frequency * length for frequency, length in pairs)
        archive = encode(data)
        assert archive.bit_count == optimal, data
        assert len(archive.bits) == (optimal + 7) // 8, data
        assert decode(archive) == data


def test_edge_inputs():
    assert encode(b"") == Archive((0,) * 256, 0, b"")
    assert decode(encode(b"")) == b""
    same = b"\xe9" * 1_001
    archive = encode(same)
    assert archive.bit_count == 1_001
    assert archive.lengths[0xE9] == 1
    assert decode(archive) == same
    everything = bytes(range(256)) * 3
    assert decode(encode(everything)) == everything
    # the padding bits of the last byte are zero
    assert encode(bytes([1, 2, 2])).bits == bytes([0b0110_0000])
    # a byte that starts with zeros is still a whole byte
    assert encode(b"aaaaaaaaaaaaaaaab").bits == bytes([0, 0, 0b1000_0000])


def test_deep_trees_from_fibonacci_frequencies():
    fibonacci = [1, 1]
    while len(fibonacci) < 90:
        fibonacci.append(sum(fibonacci[-2:]))
    frequencies = table(dict(enumerate(fibonacci)))
    lengths = code_lengths(frequencies)
    assert list(lengths) == slow_lengths(frequencies)
    assert lengths[0] == 89
    assert lengths[89] == 1
    assert max(canonical_codes(lengths)) == 2**89 - 1


def test_long_codes_are_packed_and_read():
    lengths = tuple(table({symbol: symbol + 1 for symbol in range(40)}))
    code = 2**40 - 2  # the code of 39: thirty-nine 1s and a 0
    bits = (code << 40 | code).to_bytes(10)
    assert decode(Archive(lengths, 80, bits)) == bytes([39, 39])


def test_damaged_archives_are_refused():
    good = encode(bytes([5, 5, 5, 9, 9, 7]))
    assert decode(good) == bytes([5, 5, 5, 9, 9, 7])
    single = tuple(table({65: 1}))
    assert decode(Archive(single, 2, b"\x00")) == b"AA"
    for damaged in (
        replace(good, bit_count=8 * len(good.bits) + 1),
        replace(good, bit_count=-1),
        replace(good, bit_count=good.bit_count - 1),  # cuts the 2-bit code of 7
        replace(good, lengths=(0,) * 255),
        replace(good, lengths=(1, 1, *good.lengths[2:])),
        Archive(single, 2, bytes([0b0100_0000])),  # the only code is 0
        Archive((0,) * 256, 1, b"\x00"),
    ):
        with pytest.raises(ValueError):
            decode(damaged)


def test_code_order_does_not_depend_on_the_order_of_the_data():
    archives = {encode(bytes(order) + b"zz").lengths for order in permutations(b"abc")}
    assert len(archives) == 1


# ---- scale ----


def test_one_megabyte_each_way():
    rng = random.Random(4)
    letters = [*b"etaoinshrdlu", *range(256)]
    weights = [500, 250, *[15] * 10, *[0.4] * 256]
    data = bytes(rng.choices(letters, weights, k=1 << 20))
    with time_limit(LIMIT):
        archive = encode(data)
    assert archive.bit_count < 4 * len(data)
    with time_limit(LIMIT):
        assert decode(archive) == data
