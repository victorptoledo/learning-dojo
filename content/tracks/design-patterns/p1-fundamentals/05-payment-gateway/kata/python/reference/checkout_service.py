from payment_gateway import PaymentGateway
from payments import Payment, Receipt


class CheckoutService:
    """Takes payments at checkout through whatever gateway it is given."""

    def __init__(self, gateway: PaymentGateway) -> None:
        self._gateway = gateway

    def pay(self, payment: Payment) -> Receipt:
        if payment.cents <= 0:
            raise ValueError("amount must be positive")
        return self._gateway.charge(payment)
