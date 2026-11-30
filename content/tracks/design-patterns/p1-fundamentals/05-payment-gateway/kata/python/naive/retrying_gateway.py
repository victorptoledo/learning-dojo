from payment_gateway import PaymentGateway
from payments import GatewayUnavailable, Payment, Receipt


class RetryingGateway:
    """Decorator: tries again when the provider is unavailable, never when it declines."""

    def __init__(self, inner: PaymentGateway, max_attempts: int) -> None:
        if max_attempts < 1:
            raise ValueError("at least one attempt")
        self._inner = inner
        self._max_attempts = max_attempts

    def charge(self, payment: Payment) -> Receipt:
        for attempt in range(1, self._max_attempts + 1):
            try:
                return self._inner.charge(payment)
            except GatewayUnavailable:
                if attempt == self._max_attempts:
                    raise
        raise AssertionError("unreachable")
