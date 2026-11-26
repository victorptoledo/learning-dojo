from legacy_pay_adapter import LegacyPayAdapter
from legacy_pay_client import LegacyPayClient
from payment_gateway import PaymentGateway
from payments import Payment, Receipt
from retrying_gateway import RetryingGateway


class CheckoutService:
    """Naive: checkout delegates to a gateway now, but it kept its old counter and a handy
    constructor that wires the SDK itself, so it still knows the provider. The structure tests
    must catch it."""

    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway
        self.payments = 0

    @classmethod
    def from_client(cls, client: LegacyPayClient) -> "CheckoutService":
        return cls(RetryingGateway(LegacyPayAdapter(client), 3))

    def pay(self, payment: Payment) -> Receipt:
        if payment.cents <= 0:
            raise ValueError("amount must be positive")
        self.payments += 1
        return self._gateway.charge(payment)
