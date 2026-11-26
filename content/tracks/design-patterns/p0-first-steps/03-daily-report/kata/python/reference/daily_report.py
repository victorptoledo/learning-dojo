from collections.abc import Callable
from datetime import datetime

from daily_totals import DailyTotals
from sale_archive import SaleArchive
from sale_source import SaleSource
from text_report import format_report

type Clock = Callable[[], datetime]


class DailyReport:
    """Wires the pieces: asks the source for today's sales, totals them and formats them."""

    def __init__(self, source: SaleSource, clock: Clock) -> None:
        self.source = source
        self.clock = clock

    @classmethod
    def with_defaults(cls) -> "DailyReport":
        """The production wiring: the real archive and the system clock."""
        return cls(SaleArchive(), datetime.now)

    def render(self) -> str:
        today = self.clock().date()
        return format_report(DailyTotals.of(today, self.source.sales_on(today)))


if __name__ == "__main__":
    print(DailyReport.with_defaults().render())
