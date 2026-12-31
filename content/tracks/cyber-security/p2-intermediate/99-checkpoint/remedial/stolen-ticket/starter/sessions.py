"""Refresh tokens that work once."""

import time
from collections.abc import Callable


class Refused(Exception):
    """The token gives you nothing. The message is the reason."""


class Sessions:
    def __init__(self, clock: Callable[[], float] = time.time):
        self.clock = clock

    def login(self, user: str) -> str:
        raise NotImplementedError("todo login")

    def refresh(self, token: str) -> str:
        raise NotImplementedError("todo refresh")

    def logout(self, token: str) -> None:
        raise NotImplementedError("todo logout")

    def active(self, user: str) -> int:
        raise NotImplementedError("todo active")
