import threading
from collections.abc import Callable
from datetime import datetime, timedelta

from lease import Lease


class LeaseManager:
    """Hands out expiring leases with strictly increasing fencing tokens."""

    def __init__(self, lease_duration: timedelta, now: Callable[[], datetime]) -> None:
        if lease_duration <= timedelta(0):
            raise ValueError("a lease must last a positive time")
        self._duration = lease_duration
        self._now = now
        self._lock = threading.Lock()
        self._live: Lease | None = None
        self._last_token = 0

    def try_acquire(self, owner: str) -> Lease | None:
        """A new lease with the next token, or None while any lease is live."""
        with self._lock:
            now = self._now()
            if self._live_at(now) is not None:
                return None
            self._last_token += 1
            self._live = Lease(owner, self._last_token, now + self._duration)
            return self._live

    def renew(self, lease: Lease) -> Lease | None:
        """Extends the live lease and keeps its token."""
        with self._lock:
            now = self._now()
            if not self._is_current(lease, now):
                return None
            self._live = Lease(lease.owner, lease.token, now + self._duration)
            return self._live

    def release(self, lease: Lease) -> bool:
        """Ends the live lease; False when `lease` is not the live one."""
        with self._lock:
            if not self._is_current(lease, self._now()):
                return False
            self._live = None
            return True

    def current(self) -> Lease | None:
        """The live lease, if any."""
        with self._lock:
            return self._live_at(self._now())

    def is_safe_to_act(self, lease: Lease, margin: timedelta) -> bool:
        """True only for the live lease, and only until `margin` before it expires."""
        with self._lock:
            now = self._now()
            live = self._live_at(now)
            return live is not None and live.token == lease.token and now < live.expires_at - margin

    def _live_at(self, now: datetime) -> Lease | None:
        return self._live if self._live is not None and now < self._live.expires_at else None

    def _is_current(self, lease: Lease, now: datetime) -> bool:
        live = self._live_at(now)
        return live is not None and live.token == lease.token
