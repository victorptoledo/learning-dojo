from travel.domain.trip import Trip
from travel.messaging.suppliers import SupplierReply


def apply(trip: Trip, reply: SupplierReply) -> None:
    """Records a supplier's reservation on the trip."""
    if reply.reserved:
        trip.reserved(reply.leg, reply.detail)
