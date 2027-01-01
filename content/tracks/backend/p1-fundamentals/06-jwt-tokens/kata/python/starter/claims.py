"""What a token says, and why one is refused. Written for you."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

type Reason = Literal["malformed", "unsupported algorithm", "bad signature", "expired"]


@dataclass(frozen=True, slots=True)
class Claims:
    """Who (`sub`), until when (`exp`) and with which roles."""

    subject: str
    expires_at: datetime
    roles: tuple[str, ...] = ()


class InvalidToken(Exception):
    """A token was refused."""

    def __init__(self, reason: Reason) -> None:
        super().__init__(reason)
        self.reason = reason
