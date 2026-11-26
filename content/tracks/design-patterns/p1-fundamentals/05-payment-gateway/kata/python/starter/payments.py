from dataclasses import dataclass


@dataclass(frozen=True)
class Payment:
    """A payment to take: the customer's account, the amount in cents and the ISO currency."""

    account: str
    cents: int
    currency: str


@dataclass(frozen=True)
class Receipt:
    """Proof of an accepted payment: the provider's reference and the amount in cents."""

    reference: str
    cents: int


class PaymentDeclined(Exception):
    """The provider refused the payment. Trying again will not help."""


class GatewayUnavailable(Exception):
    """The provider could not take the payment right now. Trying again may work."""
