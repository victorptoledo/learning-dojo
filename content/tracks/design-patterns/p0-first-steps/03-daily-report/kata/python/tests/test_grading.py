import ast
import dataclasses
import typing
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path

import pytest
from daily_report import DailyReport
from daily_totals import DailyTotals
from sale import Sale
from sale_archive import SaleArchive
from sale_source import SaleSource
from text_report import format_report

DAY = date(2026, 3, 14)
NIGHT = datetime(2026, 3, 14, 23, 30, tzinfo=UTC)


def clock() -> datetime:
    return NIGHT


class RecordingSource:
    def __init__(self, *sales: Sale) -> None:
        self.sales = list(sales)
        self.asked: list[date] = []

    def sales_on(self, day: date) -> list[Sale]:
        self.asked.append(day)
        return [dataclasses.replace(sale, day=day) for sale in self.sales]


def report_class() -> ast.ClassDef:
    tree = ast.parse(Path("daily_report.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "DailyReport":
            return node
    pytest.fail("daily_report.py should define the class DailyReport")


def calls(tree: ast.AST) -> list[str]:
    """`a.b.c(...)` -> "c", `name(...)` -> "name"."""
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute):
                names.append(func.attr)
            elif isinstance(func, ast.Name):
                names.append(func.id)
    return names


def test_the_report_asks_the_source_for_the_day_of_the_clock():
    source = RecordingSource(Sale("bagel", DAY, 199))
    text = DailyReport(source, clock).render()
    assert source.asked == [DAY]
    assert text == "Sales on 2026-03-14\nbagel: 1.99\nTOTAL: 1.99"


def test_the_clock_zone_decides_the_day():
    tokyo = timezone(timedelta(hours=9))
    report = DailyReport(RecordingSource(), lambda: NIGHT.astimezone(tokyo))
    assert report.render() == "No sales on 2026-03-15"


def test_amounts_keep_two_decimals():
    source = RecordingSource(Sale("a", DAY, 5), Sale("b", DAY, 1000), Sale("c", DAY, 12345))
    assert DailyReport(source, clock).render() == (
        "Sales on 2026-03-14\na: 0.05\nb: 10.00\nc: 123.45\nTOTAL: 133.50"
    )


def test_totals_ignore_other_days_and_cannot_be_changed():
    totals = DailyTotals.of(
        DAY,
        [Sale("tea", DAY, 300), Sale("tea", DAY - timedelta(days=1), 999), Sale("jam", DAY, 450)],
    )
    assert totals.grand_total() == 750
    assert list(totals.by_product) == ["jam", "tea"]
    assert totals.day == DAY
    with pytest.raises(TypeError):
        totals.by_product["x"] = 1  # the totals mapping should be read-only


def test_structure_the_archive_is_one_sale_source_among_others():
    assert typing.is_protocol(SaleSource), "SaleSource should be a typing.Protocol"
    assert isinstance(SaleArchive(), SaleSource), (
        "SaleArchive should satisfy SaleSource (a @runtime_checkable Protocol with sales_on)"
    )
    assert dataclasses.is_dataclass(DailyTotals), "DailyTotals should be a dataclass"
    assert DailyTotals.__dataclass_params__.frozen, "DailyTotals should be frozen"
    today = date.today()
    sales = SaleArchive().sales_on(today)
    assert len(sales) == 3
    assert all(sale.day == today for sale in sales)


def test_structure_the_report_depends_only_on_a_sale_source_and_a_clock():
    source = RecordingSource()
    report = DailyReport(source, clock)
    held = {id(value) for value in vars(report).values()}
    assert held == {id(source), id(clock)}, (
        "DailyReport should hold the SaleSource and the clock it is given, nothing else"
    )
    code = report_class()
    assert not {"now", "today"} & set(calls(code)), (
        "DailyReport must read the day from its clock: self.clock().date()"
    )
    assert calls(code).count("SaleArchive") == 1, (
        "only the production wiring (with_defaults) may create a SaleArchive"
    )


def test_structure_the_report_neither_adds_up_nor_formats():
    code = report_class()
    loops = (ast.For, ast.While, ast.ListComp, ast.DictComp, ast.GeneratorExp)
    for node in ast.walk(code):
        assert not isinstance(node, loops), (
            "DailyReport should delegate the arithmetic to DailyTotals; found a loop"
        )
        assert not isinstance(node, (ast.AugAssign, ast.JoinedStr)), (
            "DailyReport should neither add up (+=) nor build text (f-strings); "
            "that belongs to DailyTotals and format_report"
        )
    assert not {"join", "format", "append", "sum"} & set(calls(code)), (
        "DailyReport should hand the layout over to text_report.format_report"
    )
    assert format_report(DailyTotals.of(DAY, [Sale("x", DAY, 1)])) == (
        "Sales on 2026-03-14\nx: 0.01\nTOTAL: 0.01"
    )
    assert "coffee: 7.00" in DailyReport.with_defaults().render()
