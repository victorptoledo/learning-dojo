"""The anti-corruption layer: the only module that speaks the CRM's language."""

from legacy.crm import CrmClient
from rentals.booking.domain.customer import Customer, Standing

_STANDINGS = {"A": Standing.GOOD, "S": Standing.SUSPENDED, "X": Standing.CLOSED}


class CrmCustomerDirectory:
    """Finds booking's customers in the CRM."""

    def __init__(self, crm: CrmClient) -> None:
        self._crm = crm

    def find(self, customer_id: str) -> Customer | None:
        record = self._crm.fetch_customer(customer_id)
        if record is None:
            return None
        status = record["STAT_CD"]
        if status not in _STANDINGS:
            raise RuntimeError(f"unknown CRM status {status}")
        return Customer(
            id=customer_id,
            display_name=_display_name(record["CUST_NM"]),
            standing=_STANDINGS[status],
            credit_limit_cents=int(record["CRDT_LMT"]),
            business=record.get("SEG") == "02",
        )


def _display_name(crm_name: str) -> str:
    """ "HOPPER, GRACE BREWSTER" becomes "Grace Brewster Hopper"."""
    family, _, given = crm_name.partition(",")
    return " ".join(word.capitalize() for word in f"{given} {family}".split())
