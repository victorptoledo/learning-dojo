from collections.abc import Callable
from pathlib import Path

import pytest
from checkout_service import CheckoutService
from legacy_pay_adapter import LegacyPayAdapter
from legacy_pay_client import LegacyPayClient
from metered_gateway import MeteredGateway
from payment_gateway import PaymentGateway
from payments import GatewayUnavailable, Payment, PaymentDeclined, Receipt
from retrying_gateway import RetryingGateway

PAYMENT = Payment("acc-9", 2599, "EUR")


class FakeSdk(LegacyPayClient):
    """The grader's own fake SDK: scripted status codes, recorded calls."""

    def __init__(self, *statuses: int) -> None:
        super().__init__()
        self.statuses = list(statuses)
        self.calls: list[str] = []

    def submit(self, account: str, amount: str, currency_code: str) -> int:
        self.calls.append(f"{account} {amount} {currency_code}")
        super().submit(account, amount, currency_code)
        return self.statuses.pop(0) if self.statuses else self.OK


class FnGateway:
    """A gateway made of a function, to wrap with the decorators."""

    def __init__(self, charge: Callable[[Payment], Receipt]) -> None:
        self._charge = charge

    def charge(self, payment: Payment) -> Receipt:
        return self._charge(payment)


def test_the_adapter_translates_amounts_and_status_codes():
    sdk = FakeSdk(LegacyPayClient.OK, LegacyPayClient.DECLINED, LegacyPayClient.BUSY, LegacyPayClient.OK)
    adapter = LegacyPayAdapter(sdk)
    assert adapter.charge(PAYMENT) == Receipt("LP-1", 2599)
    with pytest.raises(PaymentDeclined):
        adapter.charge(PAYMENT)
    with pytest.raises(GatewayUnavailable):
        adapter.charge(PAYMENT)
    assert adapter.charge(Payment("acc-2", 7, "USD")) == Receipt("LP-4", 7)
    adapter.charge(Payment("acc-3", 100_000, "GBP"))
    assert sdk.calls == [
        "acc-9 25.99 EUR",
        "acc-9 25.99 EUR",
        "acc-9 25.99 EUR",
        "acc-2 0.07 USD",
        "acc-3 1000.00 GBP",
    ]


def test_retrying_stops_at_the_first_success_or_the_last_attempt():
    sdk = FakeSdk(LegacyPayClient.BUSY, LegacyPayClient.BUSY, LegacyPayClient.OK)
    assert RetryingGateway(LegacyPayAdapter(sdk), 3).charge(PAYMENT).reference == "LP-3"

    always_busy = FakeSdk(*[LegacyPayClient.BUSY] * 4)
    with pytest.raises(GatewayUnavailable):
        RetryingGateway(LegacyPayAdapter(always_busy), 2).charge(PAYMENT)
    assert len(always_busy.calls) == 2
    with pytest.raises(ValueError):
        RetryingGateway(FnGateway(lambda payment: Receipt("x", 1)), 0)


def test_retrying_never_repeats_a_declined_payment():
    calls = []

    def declining(payment: Payment) -> Receipt:
        calls.append(payment)
        raise PaymentDeclined("no")

    with pytest.raises(PaymentDeclined):
        RetryingGateway(FnGateway(declining), 5).charge(PAYMENT)
    assert len(calls) == 1


def test_decorators_wrap_any_gateway_and_their_order_matters():
    busy_twice = (LegacyPayClient.BUSY, LegacyPayClient.BUSY, LegacyPayClient.OK)
    outside = MeteredGateway(RetryingGateway(LegacyPayAdapter(FakeSdk(*busy_twice)), 3))
    outside.charge(PAYMENT)
    assert (outside.successes, outside.failures) == (1, 0), "metering outside the retries counts payments"

    inside = MeteredGateway(LegacyPayAdapter(FakeSdk(*busy_twice)))
    RetryingGateway(inside, 3).charge(PAYMENT)
    assert (inside.successes, inside.failures) == (1, 2), "metering inside the retries counts attempts"


def test_the_metered_gateway_rethrows_what_it_counts():
    boom = PaymentDeclined("declined")

    def failing(payment: Payment) -> Receipt:
        raise boom

    metered = MeteredGateway(FnGateway(failing))
    with pytest.raises(PaymentDeclined) as raised:
        metered.charge(PAYMENT)
    assert raised.value is boom
    assert metered.failures == 1


def test_checkout_validates_and_delegates():
    seen = []

    def recording(payment: Payment) -> Receipt:
        seen.append(payment)
        return Receipt("R-1", payment.cents)

    checkout = CheckoutService(FnGateway(recording))
    assert checkout.pay(PAYMENT) == Receipt("R-1", 2599)
    with pytest.raises(ValueError):
        checkout.pay(Payment("acc", 0, "EUR"))
    assert seen == [PAYMENT]


def test_structure_only_the_adapter_knows_the_sdk():
    gateway = FnGateway(lambda payment: Receipt("x", 1))
    for decorator in (LegacyPayAdapter(FakeSdk()), RetryingGateway(gateway, 2), MeteredGateway(gateway)):
        assert isinstance(decorator, PaymentGateway), (
            f"{type(decorator).__name__} should satisfy PaymentGateway (a runtime_checkable Protocol)"
        )
    held = list(vars(CheckoutService(gateway)).values())
    assert held == [gateway], "CheckoutService should hold only the PaymentGateway it is given"
    for module in ("checkout_service.py", "retrying_gateway.py", "metered_gateway.py"):
        assert "LegacyPayClient" not in Path(module).read_text(encoding="utf-8"), (
            f"{module} must not know the SDK: that is the adapter's job"
        )
    assert gateway in vars(RetryingGateway(gateway, 2)).values(), "RetryingGateway should wrap a PaymentGateway"
    assert gateway in vars(MeteredGateway(gateway)).values(), "MeteredGateway should wrap a PaymentGateway"
