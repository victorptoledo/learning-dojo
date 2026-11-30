from typing import Protocol, runtime_checkable

from payments import Payment, Receipt


@runtime_checkable
class PaymentGateway(Protocol):
    """What checkout needs from a payment provider, in our own terms. Raises PaymentDeclined
    or GatewayUnavailable."""

    def charge(self, payment: Payment) -> Receipt: ...
