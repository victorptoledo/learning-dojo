from dataclasses import dataclass


@dataclass(frozen=True)
class LedgerEntry:
    """One posted line. Do not change it."""

    id: str
    customer_id: str
    reference: str
    amount_cents: int


class Ledger:
    """Billing's book of charges. Do not change it."""

    def __init__(self) -> None:
        self._entries: list[LedgerEntry] = []

    def post(self, customer_id: str, reference: str, amount_cents: int) -> str:
        entry_id = f"CH-{len(self._entries) + 1}"
        self._entries.append(LedgerEntry(entry_id, customer_id, reference, amount_cents))
        return entry_id

    def entries(self) -> list[LedgerEntry]:
        return list(self._entries)
