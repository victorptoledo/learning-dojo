"""Refresh tokens that work once."""

import hashlib
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass

DAY = 24 * 60 * 60
TOKEN_AGE = 14 * DAY
FAMILY_AGE = 90 * DAY
GRACE = 10


class Refused(Exception):
    """The token gives you nothing. The message is the reason."""


@dataclass
class Family:
    user: str
    started: float
    ended: bool = False


@dataclass
class Token:
    family: Family
    made: float
    used: float | None = None
    next_digest: str | None = None


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8", "surrogatepass")).hexdigest()


class Sessions:
    def __init__(self, clock: Callable[[], float] = time.time):
        self.clock = clock
        self._tokens: dict[str, Token] = {}
        # The newest token of each family, in case that the answer gets lost.
        self._last_answer: dict[int, str] = {}

    def _new_token(self, family: Family) -> str:
        text = secrets.token_urlsafe(32)
        self._tokens[_digest(text)] = Token(family, self.clock())
        return text

    def login(self, user: str) -> str:
        return self._new_token(Family(user, self.clock()))

    def _is_old(self, token: Token) -> bool:
        now = self.clock()
        return now - token.made >= TOKEN_AGE or now - token.family.started >= FAMILY_AGE

    def refresh(self, token: str) -> str:
        found = self._tokens.get(_digest(token))
        if found is None:
            raise Refused("unknown")
        family = found.family
        if family.ended:
            raise Refused("ended")
        if self._is_old(found):
            raise Refused("expired")
        if found.used is None:
            found.used = self.clock()
            text = self._new_token(family)
            found.next_digest = _digest(text)
            self._last_answer[id(family)] = text
            return text
        follower = self._tokens[found.next_digest]
        if self.clock() - found.used < GRACE and follower.used is None:
            return self._last_answer[id(family)]
        family.ended = True
        self._last_answer.pop(id(family), None)
        raise Refused("reused")

    def logout(self, token: str) -> None:
        found = self._tokens.get(_digest(token))
        if found is not None:
            found.family.ended = True

    def active(self, user: str) -> int:
        return sum(
            1
            for token in self._tokens.values()
            if token.used is None and token.family.user == user and not token.family.ended and not self._is_old(token)
        )
