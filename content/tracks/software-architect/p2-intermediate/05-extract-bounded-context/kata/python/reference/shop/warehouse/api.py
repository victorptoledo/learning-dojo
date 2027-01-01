"""What the warehouse publishes for its customers."""

from typing import Protocol


class Stock(Protocol):
    def reserve(self, sku: str, quantity: int) -> bool:
        """Takes `quantity` off the shelf, or returns False and changes nothing."""
        ...
