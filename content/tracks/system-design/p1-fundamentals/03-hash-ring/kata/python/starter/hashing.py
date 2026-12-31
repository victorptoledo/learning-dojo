"""A stable 64-bit hash: the same text gives the same value on every machine."""

import hashlib


def hash64(text: str) -> int:
    """The first 8 bytes of the MD5 digest of the UTF-8 text, as an unsigned integer."""
    return int.from_bytes(hashlib.md5(text.encode()).digest()[:8])
