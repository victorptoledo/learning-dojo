from collections.abc import Callable
from datetime import datetime

from sale_archive import SaleArchive
from sale_source import SaleSource

type Clock = Callable[[], datetime]


class DailyReport:
    """Naive: the source and the clock are injected, so it is testable, but render() still
    adds up and formats by itself. The structure tests must catch it."""

    def __init__(self, source: SaleSource, clock: Clock) -> None:
        self.source = source
        self.clock = clock

    @classmethod
    def with_defaults(cls) -> "DailyReport":
        return cls(SaleArchive(), datetime.now)

    def render(self) -> str:
        today = self.clock().date()
        totals: dict[str, int] = {}
        for sale in self.source.sales_on(today):
            totals[sale.product] = totals.get(sale.product, 0) + sale.cents
        if not totals:
            return f"No sales on {today.isoformat()}"
        lines = [f"Sales on {today.isoformat()}"]
        for product in sorted(totals):
            lines.append(f"{product}: {totals[product] // 100}.{totals[product] % 100:02d}")
        grand = sum(totals.values())
        lines.append(f"TOTAL: {grand // 100}.{grand % 100:02d}")
        return "\n".join(lines)
