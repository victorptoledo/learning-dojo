"""Text helpers for a chat room."""

from collections.abc import Iterable


def plain(name: str) -> str:
    """A key without accents, case, compatibility forms or outer spaces."""
    raise NotImplementedError("todo: write plain()")


def mask(text: str, words: Iterable[str]) -> str:
    """The text with every whole word in `words` replaced by stars."""
    raise NotImplementedError("todo: write mask()")


def parse_size(text: str) -> int:
    """The number of bytes in a size such as `10 KB`; ValueError otherwise."""
    raise NotImplementedError("todo: write parse_size()")
