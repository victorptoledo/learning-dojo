from legacy_pay_client import LegacyPayClient
from payments import GatewayUnavailable, Payment, PaymentDeclined, Receipt


class LegacyPayAdapter:
    """Adapter: makes the 2011 SDK look like a PaymentGateway. The only class that knows it."""

    def __init__(self, client: LegacyPayClient) -> None:
        self._client = client

    def charge(self, payment: Payment) -> Receipt:
        amount = f"{payment.cents // 100}.{payment.cents % 100:02d}"
        status = self._client.submit(payment.account, amount, payment.currency)
        match status:
            case LegacyPayClient.OK:
                return Receipt(self._client.last_reference() or "", payment.cents)
            case LegacyPayClient.DECLINED:
                raise PaymentDeclined(f"declined: {payment.account}")
            case LegacyPayClient.BUSY:
                raise GatewayUnavailable("provider busy")
            case _:
                raise GatewayUnavailable(f"unknown provider status {status}")
