from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Lease:
    """`owner` may act until `expires_at`, and stamps its writes with `token`."""

    owner: str
    token: int
    expires_at: datetime


class StaleTokenError(Exception):
    """Raised by the store when a write carries a token older than one it has already seen."""
