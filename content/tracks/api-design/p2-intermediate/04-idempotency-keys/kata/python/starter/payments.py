"""The card processor, the clock, the messages and the errors. Written for you."""

import threading
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """The names are `amount_cents` in Python and `amountCents` in JSON."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class PaymentRequest(CamelModel):
    account: str = Field(min_length=1)
    amount_cents: int = Field(gt=0)


class RefundRequest(CamelModel):
    payment_id: str = Field(min_length=1)
    amount_cents: int = Field(gt=0)


@dataclass(frozen=True)
class Reply:
    """What an endpoint answers. A 5xx status means that nothing was done."""

    status: int
    body: dict[str, Any]
    headers: dict[str, str] = field(default_factory=dict)


class KeyMissing(Exception):
    """400: the request has no Idempotency-Key header, or a blank one."""

    def __init__(self) -> None:
        super().__init__("this operation needs an Idempotency-Key header")


class KeyReused(Exception):
    """422: the key was already used for a different request."""

    def __init__(self, key: str) -> None:
        super().__init__(f"idempotency key {key} was already used for a different request")


class RequestInProgress(Exception):
    """409: the first request with this key has not finished yet."""

    def __init__(self, key: str) -> None:
        super().__init__(f"a request with idempotency key {key} is still being processed")


class CardDeclined(Exception):
    pass


class GatewayUnavailable(Exception):
    def __init__(self) -> None:
        super().__init__("the card processor did not answer")


class Ticker:
    """The current time, which the tests can move forward."""

    def __init__(self) -> None:
        self._now = datetime(2026, 6, 1, 9, tzinfo=UTC)

    def now(self) -> datetime:
        return self._now

    def advance(self, duration: timedelta) -> None:
        self._now += duration


class Gateway:
    """The card processor. Every successful or declined charge moves money (or at least costs a
    fee), so the tests count them. Amounts ending in 13 are declined. It is slow, and tests can
    make the next call fail as if the network dropped."""

    def __init__(self) -> None:
        self.charges = 0
        self.refunds = 0
        self.fail_next_charge = False
        self._lock = threading.Lock()

    def charge(self, account: str, amount_cents: int) -> str:
        """Charges the account and returns the charge id."""
        time.sleep(0.04)
        with self._lock:
            if self.fail_next_charge:
                self.fail_next_charge = False
                raise GatewayUnavailable
            self.charges += 1
            if amount_cents % 100 == 13:
                raise CardDeclined(f"card of {account} declined")
            return f"ch_{self.charges}"

    def refund(self, payment_id: str, amount_cents: int) -> str:
        """Refunds part or all of a charge and returns the refund id."""
        time.sleep(0.04)
        with self._lock:
            self.refunds += 1
            return f"re_{self.refunds}"
