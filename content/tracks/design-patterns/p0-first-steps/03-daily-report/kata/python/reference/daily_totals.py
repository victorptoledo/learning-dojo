from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from types import MappingProxyType

from sale import Sale


@dataclass(frozen=True)
class DailyTotals:
    """The arithmetic of the report, with no I/O: easy to test on its own."""

    day: date
    by_product: Mapping[str, int]

    def __post_init__(self) -> None:
        ordered = dict(sorted(self.by_product.items()))
        object.__setattr__(self, "by_product", MappingProxyType(ordered))

    @classmethod
    def of(cls, day: date, sales: Iterable[Sale]) -> "DailyTotals":
        """Totals per product of the sales made on `day`; sales of other days are ignored."""
        totals: dict[str, int] = {}
        for sale in sales:
            if sale.day == day:
                totals[sale.product] = totals.get(sale.product, 0) + sale.cents
        return cls(day, totals)

    def grand_total(self) -> int:
        return sum(self.by_product.values())
