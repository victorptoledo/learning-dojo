"""Copies customer_name into customer for the rows from before the migration."""

from orders import Orders


class OrderBackfill:
    def __init__(self, orders: Orders) -> None:
        self._orders = orders

    def run_batch(self, batch_size: int) -> int:
        """Fills up to `batch_size` rows, lowest ids first, and returns how many it changed."""
        raise NotImplementedError("todo copy the old column into the new one")

    def remaining(self) -> int:
        """How many rows still have no customer: the contract step waits for zero."""
        raise NotImplementedError("todo count the rows without a customer")
