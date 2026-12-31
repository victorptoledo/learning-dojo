from typing import NamedTuple


class Move(NamedTuple):
    """One partition changing owner."""

    partition: int
    source: str
    target: str
