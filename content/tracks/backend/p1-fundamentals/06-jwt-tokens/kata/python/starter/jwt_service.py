"""Issues and verifies HS256 JSON Web Tokens."""

from collections.abc import Callable, Sequence
from datetime import datetime, timedelta

from claims import Claims


class JwtService:
    def __init__(self, secret: bytes, now: Callable[[], datetime]) -> None:
        self._secret = secret
        self._now = now

    def issue(self, subject: str, roles: Sequence[str], lifetime: timedelta) -> str:
        raise NotImplementedError("todo base64url(header).base64url(payload).base64url(signature)")

    def verify(self, token: str | None) -> Claims:
        raise NotImplementedError("todo check the token in the order of the README")
