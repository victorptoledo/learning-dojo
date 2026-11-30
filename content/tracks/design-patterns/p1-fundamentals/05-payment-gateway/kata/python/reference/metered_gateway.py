from payment_gateway import PaymentGateway
from payments import Payment, Receipt


class MeteredGateway:
    """Decorator: counts the calls that succeed and the calls that fail, and changes nothing
    else."""

    def __init__(self, inner: PaymentGateway) -> None:
        self._inner = inner
        self._successes = 0
        self._failures = 0

    def charge(self, payment: Payment) -> Receipt:
        try:
            receipt = self._inner.charge(payment)
        except Exception:
            self._failures += 1
            raise
        self._successes += 1
        return receipt

    @property
    def successes(self) -> int:
        return self._successes

    @property
    def failures(self) -> int:
        return self._failures
