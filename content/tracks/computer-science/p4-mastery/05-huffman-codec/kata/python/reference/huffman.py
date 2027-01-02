"""Canonical Huffman coding for bytes. See README.md."""

import heapq
import math
from collections import Counter


def frequencies(data: bytes) -> dict[int, int]:
    return dict(Counter(data))


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    total = len(data)
    return -sum(n / total * math.log2(n / total) for n in Counter(data).values())


def code_lengths(freqs: dict[int, int]) -> dict[int, int]:
    symbols = [s for s, n in freqs.items() if n > 0]
    if not symbols:
        return {}
    if len(symbols) == 1:
        return {symbols[0]: 1}
    # Each heap entry: (weight, tie-breaker, symbols in this subtree).
    heap = [(freqs[s], s, [s]) for s in sorted(symbols)]
    heapq.heapify(heap)
    lengths = dict.fromkeys(symbols, 0)
    counter = 256
    while len(heap) > 1:
        w1, _, s1 = heapq.heappop(heap)
        w2, _, s2 = heapq.heappop(heap)
        for s in s1 + s2:
            lengths[s] += 1
        heapq.heappush(heap, (w1 + w2, counter, s1 + s2))
        counter += 1
    return lengths


def canonical_codes(lengths: dict[int, int]) -> dict[int, str]:
    codes = {}
    code = 0
    previous = 0
    for symbol in sorted(lengths, key=lambda s: (lengths[s], s)):
        length = lengths[symbol]
        code <<= length - previous
        codes[symbol] = format(code, f"0{length}b")
        code += 1
        previous = length
    return codes


def encode(data: bytes) -> bytes:
    if not data:
        return b""
    lengths = code_lengths(frequencies(data))
    codes = canonical_codes(lengths)
    header = bytearray([len(lengths) - 1])
    for symbol in sorted(lengths):
        header += bytes([symbol, lengths[symbol]])
    header += len(data).to_bytes(4, "big")
    bits = "".join(codes[b] for b in data)
    bits += "0" * (-len(bits) % 8)
    return bytes(header) + int(bits, 2).to_bytes(len(bits) // 8, "big") if bits else bytes(header)


def decode(blob: bytes) -> bytes:
    if not blob:
        return b""
    count = blob[0] + 1
    end = 1 + 2 * count
    if len(blob) < end + 4:
        raise ValueError("truncated header")
    lengths = {}
    for i in range(count):
        symbol, length = blob[1 + 2 * i], blob[2 + 2 * i]
        if length == 0 or symbol in lengths:
            raise ValueError("bad code table")
        lengths[symbol] = length
    size = int.from_bytes(blob[end:end + 4], "big")
    decoding = {code: symbol for symbol, code in canonical_codes(lengths).items()}
    out = bytearray()
    current = ""
    for byte in blob[end + 4:]:
        for bit in format(byte, "08b"):
            current += bit
            if current in decoding:
                out.append(decoding[current])
                current = ""
                if len(out) == size:
                    return bytes(out)
    raise ValueError("truncated data")
