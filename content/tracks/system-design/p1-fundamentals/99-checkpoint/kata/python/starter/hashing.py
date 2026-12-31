"""Stable hashes from the MD5 digest of a text."""

import hashlib


def hash128(text: str) -> tuple[int, int]:
    """(h1, h2): the first and the last 8 bytes of the digest, as unsigned integers."""
    digest = hashlib.md5(text.encode()).digest()
    return int.from_bytes(digest[:8]), int.from_bytes(digest[8:])


def hash64(text: str) -> int:
    """The first 8 bytes of the digest."""
    return hash128(text)[0]
