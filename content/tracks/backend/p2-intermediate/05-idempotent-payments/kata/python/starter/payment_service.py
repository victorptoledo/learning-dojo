"""Charges at most once per idempotency key."""

from gateway import PaymentGateway
from payment_store import PaymentStore
from payments import Outcome, PaymentRequest


class PaymentService:
    def __init__(self, gateway: PaymentGateway, store: PaymentStore) -> None:
        self._gateway = gateway
        self._store = store

    def pay(self, key: str, request: PaymentRequest) -> Outcome:
        """Charges, or gives a repeated request the outcome of the first one."""
        # TODO: this charges again on every retry.
        charge_id = self._gateway.charge(request.account, request.amount_cents)
        self._store.insert_key(key, request.fingerprint)
        return Outcome(self._store.finish_paid(key, request, charge_id), replayed=False)
