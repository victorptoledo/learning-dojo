"""What billing publishes for other contexts. Do not change the request and the receipt."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ChargeRequest:
    customer_id: str
    reference: str
    amount_cents: int


@dataclass(frozen=True)
class ChargeReceipt:
    charge_id: str
    customer_id: str
    reference: str
    amount_cents: int


class Billing(Protocol):
    def charge(self, request: ChargeRequest) -> ChargeReceipt: ...

    def charges(self) -> list[ChargeReceipt]: ...
