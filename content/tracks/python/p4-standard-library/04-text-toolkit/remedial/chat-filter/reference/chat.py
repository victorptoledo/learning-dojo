"""Text helpers for a chat room."""

import re
import unicodedata
from collections.abc import Iterable

SIZE = re.compile(r"\s*([0-9]+)\s*(B|KB|MB)\s*", re.ASCII | re.IGNORECASE)
UNITS = {"B": 1, "KB": 1024, "MB": 1024 * 1024}


def plain(name: str) -> str:
    """A key without accents, case, compatibility forms or outer spaces."""
    decomposed = unicodedata.normalize("NFKD", name)
    letters = "".join(char for char in decomposed if not unicodedata.combining(char))
    return letters.casefold().strip()


def mask(text: str, words: Iterable[str]) -> str:
    """The text with every whole word in `words` replaced by stars."""
    # An alternation takes the first branch that matches, so the longest goes first.
    terms = sorted({word for word in words if word}, key=len, reverse=True)
    if not terms:
        return text
    choices = "|".join(re.escape(term) for term in terms)
    pattern = re.compile(rf"(?<!\w)(?:{choices})(?!\w)", re.IGNORECASE)
    return pattern.sub(lambda match: "*" * len(match[0]), text)


def parse_size(text: str) -> int:
    """The number of bytes in a size such as `10 KB`; ValueError otherwise."""
    match = SIZE.fullmatch(text)
    if match is None:
        raise ValueError(f"not a size: {text!r}")
    return int(match[1]) * UNITS[match[2].upper()]
