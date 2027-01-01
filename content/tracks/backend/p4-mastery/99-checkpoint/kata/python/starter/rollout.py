"""Decides whether a flag is on for a user."""

from flags import FlagStore


class Rollout:
    def __init__(self, flags: FlagStore) -> None:
        self._flags = flags

    def enabled(self, flag: str, user: str) -> bool:
        """The same user always gets the same answer."""
        raise NotImplementedError(
            "todo look at the flag, its allow list and the bucket of the user"
        )
