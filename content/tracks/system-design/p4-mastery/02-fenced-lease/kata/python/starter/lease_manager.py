from collections.abc import Callable
from datetime import datetime, timedelta

from lease import Lease


class LeaseManager:
    """Hands out expiring leases with strictly increasing fencing tokens."""

    def __init__(self, lease_duration: timedelta, now: Callable[[], datetime]) -> None:
        raise NotImplementedError("todo lease manager")

    def try_acquire(self, owner: str) -> Lease | None:
        """A new lease with the next token, or None while any lease is live."""
        raise NotImplementedError("todo try acquire")

    def renew(self, lease: Lease) -> Lease | None:
        """Extends the live lease and keeps its token."""
        raise NotImplementedError("todo renew")

    def release(self, lease: Lease) -> bool:
        """Ends the live lease; False when `lease` is not the live one."""
        raise NotImplementedError("todo release")

    def current(self) -> Lease | None:
        """The live lease, if any."""
        raise NotImplementedError("todo current")

    def is_safe_to_act(self, lease: Lease, margin: timedelta) -> bool:
        """True only for the live lease, and only until `margin` before it expires."""
        raise NotImplementedError("todo is safe to act")
