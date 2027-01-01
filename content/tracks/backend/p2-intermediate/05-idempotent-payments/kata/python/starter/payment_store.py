"""Stands for the database: every method is one short transaction. Written for you."""

import threading
from dataclasses import dataclass, replace

from payments import Payment, PaymentRequest


@dataclass(frozen=True, slots=True)
class KeyRecord:
    """What happened to one key. Neither paid nor declined: the first request is still running."""

    fingerprint: str
    payment: Payment | None = None
    declined: str | None = None


class DuplicateKey(Exception):
    """The key is already there, as with a primary key."""


class PaymentStore:
    def __init__(self) -> None:
        self._keys: dict[str, KeyRecord] = {}
        self._payments: list[Payment] = []
        self._lock = threading.Lock()

    def insert_key(self, key: str, fingerprint: str) -> None:
        """Inserts a key that is still running, or raises DuplicateKey."""
        with self._lock:
            if key in self._keys:
                raise DuplicateKey(key)
            self._keys[key] = KeyRecord(fingerprint)

    def find_key(self, key: str) -> KeyRecord | None:
        return self._keys.get(key)

    def finish_paid(self, key: str, request: PaymentRequest, charge_id: str) -> Payment:
        """Saves the payment and finishes the key, in one transaction."""
        with self._lock:
            payment = Payment(
                id=len(self._payments) + 1,
                account=request.account,
                amount_cents=request.amount_cents,
                charge_id=charge_id,
            )
            self._payments.append(payment)
            self._keys[key] = replace(self._keys[key], payment=payment)
            return payment

    def finish_declined(self, key: str, message: str) -> None:
        with self._lock:
            self._keys[key] = replace(self._keys[key], declined=message)
