"""Links to set a new password."""

import time
from collections.abc import Callable, Collection

ANSWER = "If this address is known, we sent a link."


class ResetLinks:
    def __init__(self, rows: dict[str, dict], clock: Callable[[], float] = time.time):
        self.rows = rows
        self.clock = clock

    def create(self, user: str) -> str:
        raise NotImplementedError("todo create")

    def redeem(self, secret: str) -> str | None:
        raise NotImplementedError("todo redeem")

    def request(self, user: str, known_users: Collection[str], send: Callable[[str, str], None]) -> str:
        raise NotImplementedError("todo request")

    def clean_up(self) -> int:
        raise NotImplementedError("todo clean_up")
