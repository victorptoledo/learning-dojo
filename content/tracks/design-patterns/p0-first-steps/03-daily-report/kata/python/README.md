# Split the Daily Report (Python)

`DailyReport.render()` prints today's sales per product. It works, but one method decides
**where the sales come from** (`SaleArchive()`), **what day it is** (`date.today()`), **how to
add them up** and **how to print them**. You cannot test it without the real database and the
real clock, and a change to the layout means editing the same method as a change to the
arithmetic.

Refactor it so each reason to change lives in one place and the report depends on
abstractions it is given (the single responsibility and dependency inversion principles).
The output must stay exactly the same.

## The target design

| Module | What it holds |
| --- | --- |
| `sale_source.py` | `SaleSource`, a `@runtime_checkable` `typing.Protocol` with `sales_on(day: date) -> list[Sale]`: where sales come from. Any object with that method satisfies it, so a test passes a tiny fake. |
| `sale_archive.py` | `SaleArchive` keeps `all()` and its data; `sales_on(day)` returns only the sales of that day |
| `daily_totals.py` | `DailyTotals`, a frozen dataclass with `day: date` and `by_product: Mapping[str, int]`; `DailyTotals.of(day, sales)` (a classmethod) keeps the sales of `day` and totals them per product, sorted by name; `grand_total()`. The mapping is read-only (`types.MappingProxyType`). |
| `text_report.py` | `format_report(totals) -> str`: the text layout, unchanged. A module function is Python's "class with one static method". |
| `daily_report.py` | `DailyReport(source, clock)` and `render()`; the classmethod `with_defaults()` wires the real `SaleArchive` and `datetime.now`. A clock is any callable that returns the current `datetime`. |

The text format does not change:

```text
Sales on 2026-03-14
coffee: 7.05
tea: 3.00
TOTAL: 10.05
```

and a day with no sales gives `No sales on 2026-03-14`. Amounts are cents printed with two
decimals.

## What the grading tests check

- The behaviour above, with a fake `SaleSource` and a fixed clock. The day is
  `clock().date()`, so it follows the time zone of the `datetime` the clock returns.
- `DailyReport` holds only the source and the clock it is given, never calls `date.today()`
  or `datetime.now()` itself, and creates a `SaleArchive` only in `with_defaults()`.
- `DailyReport` neither adds up nor formats: no loops, comprehensions, `+=`, f-strings,
  `join` or `sum` in it. It asks, computes with `DailyTotals` and hands over to
  `format_report`.
- ruff finds no mistakes in your modules.

The visible tests in `tests/test_visible.py` describe the target design, so they fail to
import until `daily_totals.py` and the new constructor exist. Start there. Run them with
`uv run pytest`.

> Tip: move in small steps. Extract `DailyTotals.of` first (pure arithmetic), then
> `format_report`, then introduce `SaleSource` and the clock and pass them in.
