"""Decides whether a flag is on for a user."""

import zlib

from flags import FlagStore


class Rollout:
    def __init__(self, flags: FlagStore) -> None:
        self._flags = flags

    def enabled(self, flag: str, user: str) -> bool:
        """The same user always gets the same answer."""
        rule = self._flags.get(flag)
        if rule is None:
            return False
        bucket = zlib.crc32(f"{flag}:{user}".encode()) % 100
        return user in rule.allow or bucket < rule.percent
