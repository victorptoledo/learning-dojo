from rentals.billing.api import ChargeReceipt, ChargeRequest
from rentals.billing.internal.ledger import Ledger


class BillingService:
    """Provides billing's api over its own ledger."""

    def __init__(self) -> None:
        self._ledger = Ledger()

    def charge(self, request: ChargeRequest) -> ChargeReceipt:
        charge_id = self._ledger.post(request.customer_id, request.reference, request.amount_cents)
        return ChargeReceipt(
            charge_id, request.customer_id, request.reference, request.amount_cents
        )

    def charges(self) -> list[ChargeReceipt]:
        return [
            ChargeReceipt(entry.id, entry.customer_id, entry.reference, entry.amount_cents)
            for entry in self._ledger.entries()
        ]
