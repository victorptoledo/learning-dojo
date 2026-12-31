from collections.abc import Callable
from datetime import datetime, timedelta

from check import Check
from permission import Permission

MAX_TTL = timedelta(hours=1)


class ValetKeys:
    """Issues and checks signed URLs that open one object, for a short time and up to a size."""

    def __init__(self, secret: bytes, now: Callable[[], datetime]) -> None:
        raise NotImplementedError("todo valet keys")

    def issue(self, object_key: str, permission: Permission, ttl: timedelta, max_bytes: int) -> str:
        """A signed URL for one object."""
        raise NotImplementedError("todo issue")

    def verify(self, url: str, needed: Permission, content_length: int) -> Check:
        """The first check that fails, or OK."""
        raise NotImplementedError("todo verify")
