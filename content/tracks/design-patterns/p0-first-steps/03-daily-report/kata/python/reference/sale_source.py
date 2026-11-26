from datetime import date
from typing import Protocol, runtime_checkable

from sale import Sale


@runtime_checkable
class SaleSource(Protocol):
    """Where sales come from. Any object with this method will do, a test fake included."""

    def sales_on(self, day: date) -> list[Sale]: ...
