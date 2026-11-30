"""These tests describe the design you are refactoring towards, so they fail to import until
the gateway modules exist (see README.md)."""

import pytest
from checkout_service import CheckoutService
from legacy_pay_adapter import LegacyPayAdapter
from legacy_pay_client import LegacyPayClient
from metered_gateway import MeteredGateway
from payments import Payment, PaymentDeclined, Receipt
from retrying_gateway import RetryingGateway


class ScriptedClient(LegacyPayClient):
    """An SDK that answers with the given status codes, one per call, and records the amounts."""

    def __init__(self, *statuses: int) -> None:
        super().__init__()
        self.statuses = list(statuses)
        self.amounts: list[str] = []

    def submit(self, account: str, amount: str, currency_code: str) -> int:
        self.amounts.append(amount)
        super().submit(account, amount, currency_code)
        return self.statuses.pop(0) if self.statuses else self.OK


def test_the_adapter_speaks_the_sdk_language():
    client = ScriptedClient()
    gateway = LegacyPayAdapter(client)
    assert gateway.charge(Payment("acc-1", 1205, "EUR")) == Receipt("LP-1", 1205)
    assert client.amounts == ["12.05"]


def test_busy_providers_are_retried_and_counted():
    client = ScriptedClient(LegacyPayClient.BUSY, LegacyPayClient.OK)
    metered = MeteredGateway(RetryingGateway(LegacyPayAdapter(client), 3))
    checkout = CheckoutService(metered)

    assert checkout.pay(Payment("acc-1", 500, "EUR")).reference == "LP-2"
    assert metered.successes == 1
    assert metered.failures == 0


def test_declined_payments_are_not_retried():
    client = ScriptedClient(LegacyPayClient.DECLINED, LegacyPayClient.OK)
    checkout = CheckoutService(RetryingGateway(LegacyPayAdapter(client), 3))
    with pytest.raises(PaymentDeclined):
        checkout.pay(Payment("acc-1", 500, "EUR"))
    assert len(client.amounts) == 1
