"""The feature flags, as a flag service would hold them. Written for you."""

from collections.abc import Iterable
from dataclasses import dataclass

SAGA_CHECKOUT = "saga-checkout"


@dataclass(frozen=True, slots=True)
class Flag:
    """On for `percent`% of the users, and always on for the users in `allow`."""

    percent: int
    allow: frozenset[str] = frozenset()


class FlagStore:
    """Operators change the flags at run time."""

    def __init__(self) -> None:
        self._flags = {SAGA_CHECKOUT: Flag(0)}

    def get(self, name: str) -> Flag | None:
        return self._flags.get(name)

    def set(self, name: str, percent: int, allow: Iterable[str] = ()) -> None:
        self._flags[name] = Flag(percent, frozenset(allow))
