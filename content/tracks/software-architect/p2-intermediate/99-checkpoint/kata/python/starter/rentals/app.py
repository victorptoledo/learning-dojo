"""The composition root."""

from legacy.crm import CrmClient

from rentals.billing.internal.ledger import Ledger
from rentals.booking.domain.booking_service import BookingService


def create(crm: CrmClient) -> BookingService:
    return BookingService(crm, Ledger())
