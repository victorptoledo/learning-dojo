"""Places orders and writes their events."""

from database import Database
from orders import NewOrder, Order


class OrderService:
    def __init__(self, db: Database) -> None:
        self._db = db

    def place(self, request: NewOrder) -> Order:
        """Saves the order and its OrderPlaced event together, or neither."""
        raise NotImplementedError("todo insert the order and its event in one transaction")
