"""Two stable 64-bit hashes of a text, from its MD5 digest."""

import hashlib


def hash128(text: str) -> tuple[int, int]:
    """(h1, h2): the first and the last 8 bytes of the digest, as unsigned integers."""
    digest = hashlib.md5(text.encode()).digest()
    return int.from_bytes(digest[:8]), int.from_bytes(digest[8:])
