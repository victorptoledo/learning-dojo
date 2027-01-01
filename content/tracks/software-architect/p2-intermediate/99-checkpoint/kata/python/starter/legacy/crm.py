from collections.abc import Mapping


class CrmClient:
    """The legacy CRM's client library. Do not change it."""

    def __init__(self) -> None:
        self._records: dict[str, dict[str, str]] = {}

    def load(self, cust_no: str, record: Mapping[str, str]) -> None:
        """Adds a record, as the CRM's nightly import would."""
        self._records[cust_no] = dict(record)

    def fetch_customer(self, cust_no: str) -> dict[str, str] | None:
        """The raw record, or None when the customer number is unknown."""
        return self._records.get(cust_no)
