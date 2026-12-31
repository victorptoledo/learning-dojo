import heapq
from collections.abc import Sequence
from dataclasses import dataclass

SYMBOLS = 256


@dataclass(frozen=True)
class Archive:
    """The code length of each byte value, the number of bits written and the packed bits."""

    lengths: tuple[int, ...]
    bit_count: int
    bits: bytes


def code_lengths(frequencies: Sequence[int]) -> tuple[int, ...]:
    """The Huffman code length of each byte value, 0 for the unused ones."""
    if len(frequencies) != SYMBOLS or min(frequencies) < 0:
        raise ValueError("need 256 frequencies, none below 0")
    # no two trees share their smallest symbol, so the lists are never compared
    trees = [(weight, symbol, [symbol]) for symbol, weight in enumerate(frequencies) if weight]
    lengths = [0] * SYMBOLS
    if len(trees) == 1:
        lengths[trees[0][1]] = 1
    heapq.heapify(trees)
    while len(trees) > 1:
        weight_a, smallest_a, a = heapq.heappop(trees)
        weight_b, smallest_b, b = heapq.heappop(trees)
        merged = a + b
        for symbol in merged:
            lengths[symbol] += 1
        heapq.heappush(trees, (weight_a + weight_b, min(smallest_a, smallest_b), merged))
    return tuple(lengths)


def canonical_codes(lengths: Sequence[int]) -> tuple[int, ...]:
    """The canonical code of each byte value, 0 for the unused ones."""
    codes = [0] * SYMBOLS
    code = previous = 0
    for symbol in _sorted_symbols(lengths):
        length = lengths[symbol]
        code <<= length - previous
        if code >> length:
            raise ValueError("the lengths do not fit in a prefix code")
        codes[symbol] = code
        code += 1
        previous = length
    return tuple(codes)


def encode(data: bytes) -> Archive:
    """Compresses bytes into an archive."""
    lengths = code_lengths([data.count(symbol) for symbol in range(SYMBOLS)])
    codes = [*zip(canonical_codes(lengths), lengths, strict=True)]
    bits = bytearray()
    pending = count = 0  # the last bits, which do not fill a byte yet
    for symbol in data:
        code, length = codes[symbol]
        pending = pending << length | code
        count += length
        if count >= 8:
            whole, count = divmod(count, 8)
            bits += (pending >> count).to_bytes(whole)
            pending &= (1 << count) - 1
    bit_count = 8 * len(bits) + count
    if count:
        bits.append(pending << (8 - count))
    return Archive(lengths, bit_count, bytes(bits))


def decode(archive: Archive) -> bytes:
    """Restores the bytes of an archive; a damaged archive raises ValueError."""
    canonical_codes(archive.lengths)  # refuses lengths that are not a prefix code
    if not 0 <= archive.bit_count <= 8 * len(archive.bits):
        raise ValueError(f"{archive.bit_count} bits in {len(archive.bits)} bytes")
    # per length: the first canonical code, and the symbols of this length in order
    first, symbols = [0], [[]]
    for length in range(1, max(archive.lengths) + 1):
        first.append((first[-1] + len(symbols[-1])) * 2)
        symbols.append([s for s, other in enumerate(archive.lengths) if other == length])
    # ... then, for each bit:
    data = bytearray()
    code = length = 0
    left = archive.bit_count
    for byte in archive.bits:
        for shift in range(7, 7 - min(8, left), -1):
            length += 1
            if length == len(first):
                raise ValueError("bits that match no code")
            code = code << 1 | byte >> shift & 1
            index = code - first[length]
            if index < len(symbols[length]):
                data.append(symbols[length][index])
                code = length = 0
        left -= min(8, left)
    if length:
        raise ValueError("the bits end in the middle of a code")
    return bytes(data)


def _sorted_symbols(lengths: Sequence[int]) -> list[int]:
    """The byte values that are used, by code length and then by value."""
    if len(lengths) != SYMBOLS or min(lengths) < 0:
        raise ValueError("need 256 lengths, none below 0")
    return sorted((s for s in range(SYMBOLS) if lengths[s]), key=lengths.__getitem__)
