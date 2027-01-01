"""Copies customer_name into customer for the rows from before the migration."""

from orders import Orders


class OrderBackfill:
    def __init__(self, orders: Orders) -> None:
        self._orders = orders

    def run_batch(self, batch_size: int) -> int:
        """Fills up to `batch_size` rows, lowest ids first, and returns how many it changed."""
        return self._orders.connection.execute(
            "update orders set customer = customer_name where id in"
            " (select id from orders where customer is null order by id limit ?)",
            (batch_size,),
        ).rowcount

    def remaining(self) -> int:
        """How many rows still have no customer: the contract step waits for zero."""
        return self._orders.connection.execute(
            "select count(*) from orders where customer is null"
        ).fetchone()[0]
