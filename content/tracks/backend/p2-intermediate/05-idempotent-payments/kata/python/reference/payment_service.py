"""Charges at most once per idempotency key."""

from gateway import PaymentGateway
from payment_store import DuplicateKey, PaymentStore
from payments import Declined, InProgress, KeyReused, Outcome, PaymentRequest


class PaymentService:
    def __init__(self, gateway: PaymentGateway, store: PaymentStore) -> None:
        self._gateway = gateway
        self._store = store

    def pay(self, key: str, request: PaymentRequest) -> Outcome:
        """Charges, or gives a repeated request the outcome of the first one."""
        try:
            self._store.insert_key(key, request.fingerprint)
        except DuplicateKey:
            return self._replay(key, request.fingerprint)
        try:
            charge_id = self._gateway.charge(request.account, request.amount_cents)
        except Declined as error:
            self._store.finish_declined(key, str(error))
            raise
        return Outcome(self._store.finish_paid(key, request, charge_id), replayed=False)

    def _replay(self, key: str, fingerprint: str) -> Outcome:
        record = self._store.find_key(key)
        if record is None:
            raise InProgress
        if record.fingerprint != fingerprint:
            raise KeyReused
        if record.payment is not None:
            return Outcome(record.payment, replayed=True)
        if record.declined is not None:
            raise Declined(record.declined)
        raise InProgress
