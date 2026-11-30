# Split the Daily Report (C#)

`DailyReport.Render()` prints today's sales per product. It works, but one method decides
**where the sales come from** (`new SaleArchive()`), **what day it is** (`DateTime.Now`),
**how to add them up** and **how to print them**. You cannot test it without the real
database and the real clock, and a change to the layout means editing the same method as a
change to the arithmetic.

Refactor it so each reason to change lives in one place and the report depends on
abstractions it is given (the single responsibility and dependency inversion principles).
The output must stay exactly the same.

## The target design

| Type | What it does |
| --- | --- |
| `interface ISaleSource` | `IReadOnlyList<Sale> SalesOn(DateOnly day)`: where sales come from. A test passes a small fake. |
| `SaleArchive : ISaleSource` | keeps `All()` and its data; `SalesOn(day)` returns only the sales of that day |
| `sealed record DailyTotals(DateOnly Day, ImmutableSortedDictionary<string, long> ByProduct)` | `static DailyTotals Of(DateOnly day, IEnumerable<Sale> sales)` keeps the sales of `day` and totals them per product, sorted by name (ordinal); `long GrandTotal { get; }`. The dictionary cannot be modified. |
| `static class TextReport` | `static string Format(DailyTotals totals)`: the text layout, unchanged |
| `DailyReport` | `DailyReport(ISaleSource source, TimeProvider clock)` (a primary constructor is fine) and `Render()`; `static DailyReport WithDefaults()` wires the real `SaleArchive` and `TimeProvider.System` |

`TimeProvider` is .NET's own clock abstraction: today is
`DateOnly.FromDateTime(clock.GetLocalNow().DateTime)`. The text format does not change:

```text
Sales on 2026-03-14
coffee: 7.05
tea: 3.00
TOTAL: 10.05
```

and a day with no sales gives `No sales on 2026-03-14`. Amounts are cents printed with two
decimals.

## What the grading tests check

- The behaviour above, with a fake `ISaleSource` and a fixed `TimeProvider`. The day comes
  from the clock, in the clock's time zone.
- `DailyReport` holds only an `ISaleSource` and a `TimeProvider`, never reads `DateTime.Now`
  (or `Today`, `UtcNow`, `DateTimeOffset.Now`), and uses `TimeProvider.System` and
  `new SaleArchive()` only in `WithDefaults()`.
- `DailyReport` neither adds up nor formats: no loops, `StringBuilder`, `string.Format`,
  `string.Join`, interpolated strings, `Sum`, `Aggregate` or `+=` in it. It asks, computes
  with `DailyTotals` and hands over to `TextReport`.

The visible tests in `tests/DailyReportTests.cs` describe the target design, so the project
does not compile until `ISaleSource`, `DailyTotals` and the new constructor exist. Start
there. Run them with `dotnet test`.

> Tip: move in small steps. Extract `DailyTotals.Of` first (pure arithmetic), then
> `TextReport.Format`, then introduce `ISaleSource` and the `TimeProvider` and pass them in.
