"""These tests describe the design you are refactoring towards, so they fail to import until
daily_totals and the new DailyReport constructor exist (see README.md)."""

from datetime import UTC, date, datetime

from daily_report import DailyReport
from daily_totals import DailyTotals
from sale import Sale

DAY = date(2026, 3, 14)


def clock() -> datetime:
    return datetime(2026, 3, 14, 10, 0, tzinfo=UTC)


class ListSource:
    """A fake SaleSource: any object with `sales_on(day)` will do."""

    def __init__(self, *sales: Sale) -> None:
        self.sales = list(sales)

    def sales_on(self, day: date) -> list[Sale]:
        return [sale for sale in self.sales if sale.day == day]


def test_totals_are_printed_per_product_in_name_order():
    source = ListSource(Sale("tea", DAY, 300), Sale("coffee", DAY, 350), Sale("coffee", DAY, 355))
    report = DailyReport(source, clock)

    assert report.render() == "Sales on 2026-03-14\ncoffee: 7.05\ntea: 3.00\nTOTAL: 10.05"


def test_a_day_without_sales_says_so():
    assert DailyReport(ListSource(), clock).render() == "No sales on 2026-03-14"


def test_the_totals_can_be_computed_without_any_report():
    totals = DailyTotals.of(DAY, [Sale("tea", DAY, 300), Sale("tea", DAY, 250)])
    assert totals.grand_total() == 550
    assert totals.by_product["tea"] == 550
