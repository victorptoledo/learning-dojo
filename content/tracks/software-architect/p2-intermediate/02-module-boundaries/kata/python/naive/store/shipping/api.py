"""What shipping publishes."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Shipment:
    order_id: str
    carrier: str
    cost_cents: int


class Shipping(Protocol):
    def ship(self, order_id: str, weight_grams: int) -> Shipment: ...

    def shipments(self) -> list[Shipment]: ...
