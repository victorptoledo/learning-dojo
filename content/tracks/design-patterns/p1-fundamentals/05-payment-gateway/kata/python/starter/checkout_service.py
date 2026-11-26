from legacy_pay_client import LegacyPayClient
from payments import GatewayUnavailable, Payment, PaymentDeclined, Receipt


class CheckoutService:
    """Takes payments at checkout. It speaks the SDK's language directly, and retries and
    counting are tangled into the same method, so none of it can be reused or reordered."""

    def __init__(self, client: LegacyPayClient) -> None:
        self.client = client
        self.successes = 0
        self.failures = 0

    def pay(self, payment: Payment) -> Receipt:
        if payment.cents <= 0:
            raise ValueError("amount must be positive")
        amount = f"{payment.cents // 100}.{payment.cents % 100:02d}"
        for _ in range(3):
            status = self.client.submit(payment.account, amount, payment.currency)
            if status == LegacyPayClient.OK:
                self.successes += 1
                return Receipt(self.client.last_reference() or "", payment.cents)
            if status == LegacyPayClient.DECLINED:
                self.failures += 1
                raise PaymentDeclined(f"declined: {payment.account}")
        self.failures += 1
        raise GatewayUnavailable("provider busy")
