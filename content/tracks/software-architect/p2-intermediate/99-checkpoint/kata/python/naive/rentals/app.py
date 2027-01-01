"""The composition root."""

from dataclasses import dataclass

from legacy.crm import CrmClient
from rentals.billing.api import Billing
from rentals.billing.internal.billing_service import BillingService
from rentals.booking.acl.crm_customer_directory import CrmCustomerDirectory
from rentals.booking.domain.booking_service import BookingService


@dataclass(frozen=True)
class Rentals:
    """The wired rental."""

    booking: BookingService
    billing: Billing


def create(crm: CrmClient) -> Rentals:
    billing = BillingService()
    return Rentals(BookingService(CrmCustomerDirectory(crm), billing), billing)
