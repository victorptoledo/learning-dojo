import heapq
import math
import random

import pytest

from huffman import canonical_codes, code_lengths, decode, encode, entropy, frequencies

SAMPLE = b"aaaabbc"
SAMPLE_BLOB = bytes([2, 97, 1, 98, 2, 99, 2, 0, 0, 0, 7, 0x0A, 0xC0])


def optimal_cost(freqs):
    """The weighted length of any Huffman code: the sum of every merge."""
    heap = [n for n in freqs.values() if n > 0]
    if len(heap) == 1:
        return heap[0]
    heapq.heapify(heap)
    cost = 0
    while len(heap) > 1:
        merged = heapq.heappop(heap) + heapq.heappop(heap)
        cost += merged
        heapq.heappush(heap, merged)
    return cost


def test_frequencies_and_entropy():
    assert frequencies(SAMPLE) == {97: 4, 98: 2, 99: 1}
    assert frequencies(b"") == {}
    assert entropy(b"") == 0.0
    assert entropy(b"aaaa") == 0.0
    assert entropy(bytes(range(256))) == pytest.approx(8.0)
    assert entropy(b"aabb") == pytest.approx(1.0)
    assert entropy(SAMPLE) == pytest.approx(-(4 / 7 * math.log2(4 / 7) + 2 / 7 * math.log2(2 / 7) + 1 / 7 * math.log2(1 / 7)))


def test_code_lengths_are_optimal():
    rng = random.Random(7)
    for _ in range(30):
        freqs = {s: rng.randint(1, 1000) for s in rng.sample(range(256), rng.randint(2, 40))}
        lengths = code_lengths(freqs)
        assert set(lengths) == set(freqs)
        assert sum(freqs[s] * lengths[s] for s in freqs) == optimal_cost(freqs)
        assert sum(2.0 ** -length for length in lengths.values()) == pytest.approx(1.0)


def test_single_symbol_and_empty():
    assert code_lengths({65: 10}) == {65: 1}
    assert code_lengths({}) == {}


def test_canonical_codes():
    assert canonical_codes({97: 1, 98: 2, 99: 2}) == {97: "0", 98: "10", 99: "11"}
    assert canonical_codes({5: 2, 1: 3, 9: 3, 2: 2, 7: 2}) == {2: "00", 5: "01", 7: "10", 1: "110", 9: "111"}
    codes = canonical_codes(code_lengths({s: s + 1 for s in range(30)}))
    words = sorted(codes.values())
    assert not any(b.startswith(a) for a, b in zip(words, words[1:])), "codes must be prefix-free"


def test_encode_format():
    assert encode(SAMPLE) == SAMPLE_BLOB
    assert encode(b"") == b""
    assert encode(b"zzz") == bytes([0, 122, 1, 0, 0, 0, 3, 0x00])


def test_decode_inverts_encode():
    assert decode(SAMPLE_BLOB) == SAMPLE
    assert decode(b"") == b""
    rng = random.Random(42)
    for size in [1, 2, 10, 1000, 5000]:
        data = bytes(rng.choice(b"etaoin shrdlu\n\x00\xff") for _ in range(size))
        assert decode(encode(data)) == data
    everything = bytes(range(256)) * 3
    assert decode(encode(everything)) == everything


def test_compression_tracks_entropy():
    text = (b"it was the best of times, it was the worst of times, " * 40)
    blob = encode(text)
    header = 1 + 2 * len(set(text)) + 4
    payload_bits = (len(blob) - header) * 8
    h = entropy(text)
    assert h * len(text) <= payload_bits < (h + 1) * len(text) + 8
    assert len(blob) < len(text) * 0.6


def test_decode_rejects_damage():
    with pytest.raises(ValueError):
        decode(SAMPLE_BLOB[:5])
    with pytest.raises(ValueError):
        decode(SAMPLE_BLOB[:-1])
    with pytest.raises(ValueError):
        decode(bytes([1, 97, 1, 97, 1, 0, 0, 0, 1, 0]))
