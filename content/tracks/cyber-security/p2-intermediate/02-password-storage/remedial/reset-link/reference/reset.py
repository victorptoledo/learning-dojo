"""Links to set a new password."""

import hashlib
import secrets
import time
from collections.abc import Callable, Collection

ANSWER = "If this address is known, we sent a link."
GOOD_FOR = 30 * 60


def _digest(secret: str) -> str:
    # surrogatepass: a stranger can send any text.
    return hashlib.sha256(secret.encode("utf-8", "surrogatepass")).hexdigest()


class ResetLinks:
    def __init__(self, rows: dict[str, dict], clock: Callable[[], float] = time.time):
        self.rows = rows
        self.clock = clock

    def _remove_links_of(self, user: str) -> None:
        for digest in [digest for digest, row in self.rows.items() if row["user"] == user]:
            del self.rows[digest]

    def create(self, user: str) -> str:
        self._remove_links_of(user)
        secret = secrets.token_urlsafe(32)
        self.rows[_digest(secret)] = {"user": user, "expires": self.clock() + GOOD_FOR}
        return secret

    def redeem(self, secret: str) -> str | None:
        row = self.rows.pop(_digest(secret), None)
        if row is None or self.clock() >= row["expires"]:
            return None
        return row["user"]

    def request(self, user: str, known_users: Collection[str], send: Callable[[str, str], None]) -> str:
        if user in known_users:
            secret = self.create(user)
            try:
                send(user, secret)
            except Exception:
                self._remove_links_of(user)
        return ANSWER

    def clean_up(self) -> int:
        old = [digest for digest, row in self.rows.items() if self.clock() >= row["expires"]]
        for digest in old:
            del self.rows[digest]
        return len(old)
