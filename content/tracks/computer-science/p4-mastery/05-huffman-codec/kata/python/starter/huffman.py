"""Canonical Huffman coding for bytes. See README.md."""


def frequencies(data: bytes) -> dict[int, int]:
    return {}


def entropy(data: bytes) -> float:
    return 8.0


def code_lengths(freqs: dict[int, int]) -> dict[int, int]:
    return dict.fromkeys(freqs, 8)


def canonical_codes(lengths: dict[int, int]) -> dict[int, str]:
    return {symbol: format(symbol, "08b") for symbol in lengths}


def encode(data: bytes) -> bytes:
    return data


def decode(blob: bytes) -> bytes:
    return blob
