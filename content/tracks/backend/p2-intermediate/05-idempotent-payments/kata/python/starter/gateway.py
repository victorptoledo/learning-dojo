"""The card processor. Written for you."""

import threading
import time
from typing import Protocol

from payments import Declined


class PaymentGateway(Protocol):
    def charge(self, account: str, amount_cents: int) -> str:
        """Moves real money and returns the charge id, or raises Declined."""
        ...


class FakeGateway:
    """Counts charges, declines amounts that end in 13, and is slow."""

    def __init__(self) -> None:
        self.charges = 0
        self._lock = threading.Lock()

    def charge(self, account: str, amount_cents: int) -> str:
        time.sleep(0.05)
        with self._lock:
            self.charges += 1
            if amount_cents % 100 == 13:
                raise Declined(f"card declined for {account}")
            return f"ch_{self.charges}"
