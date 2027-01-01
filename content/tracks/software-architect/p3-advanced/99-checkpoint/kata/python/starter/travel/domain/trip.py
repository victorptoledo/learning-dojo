from dataclasses import dataclass, field

from travel.domain.leg import Leg, TripStatus
from travel.messaging.suppliers import SupplierReply


@dataclass
class Trip:
    """A trip and its reservations. Anyone can change anything."""

    id: str
    traveller: str
    legs: list[Leg]
    confirmations: dict[Leg, str] = field(default_factory=dict)
    status: TripStatus = TripStatus.PENDING

    def apply(self, reply: SupplierReply) -> None:
        """Records a supplier's reply straight on the trip."""
        if not reply.reserved:
            self.status = TripStatus.CANCELLED
            return
        self.confirmations[reply.leg] = reply.detail
        if len(self.confirmations) == len(self.legs):
            self.status = TripStatus.CONFIRMED
