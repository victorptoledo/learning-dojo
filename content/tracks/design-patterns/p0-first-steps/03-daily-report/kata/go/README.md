# Split the Daily Report (Go)

`DailyReport.Render()` prints today's sales per product. It works, but one method decides
**where the sales come from** (`SaleArchive{}`), **what day it is** (`time.Now()`), **how to
add them up** and **how to print them**. You cannot test it without the real database and
the real clock, and a change to the layout means editing the same method as a change to the
arithmetic.

Refactor it so each reason to change lives in one place and the report depends on
abstractions it is given (the single responsibility and dependency inversion principles).
The output must stay exactly the same.

## The target design

| File | What it holds |
| --- | --- |
| `source.go` | `type SaleSource interface { SalesOn(day Day) []Sale }`: where sales come from; and `type SaleSourceFunc func(day Day) []Sale` with a `SalesOn` method, so a plain function is a `SaleSource` (the `http.HandlerFunc` idiom) |
| `archive.go` | `SaleArchive` keeps `All()` and its data; `SalesOn(day)` returns only the sales of that day |
| `totals.go` | `type DailyTotals struct` with unexported fields; `TotalsOf(day, sales)` keeps the sales of `day` and totals them per product; `Day()`, `GrandTotal()` and `ByProduct() []ProductTotal` (a fresh slice in product name order, so changing it changes nothing) |
| `text.go` | `FormatReport(totals DailyTotals) string`: the text layout, unchanged |
| `report.go` | `type Clock func() time.Time`; `DailyReport` holds a `SaleSource` and a `Clock`; `NewDailyReport(source, clock)` and `Render()`; `WithDefaults()` wires `SaleArchive{}` and `time.Now` |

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

- The behaviour above, with a `SaleSourceFunc` and a fixed clock. The day is
  `DayOf(clock())`, so it follows the location of the time the clock returns.
- `DailyReport` has exactly two fields, a `SaleSource` and a `Clock`; `report.go` never calls
  `time.Now()` (passing `time.Now` as the clock is fine) and builds a `SaleArchive{}` only in
  `WithDefaults()`.
- `report.go` neither adds up nor formats: no loops, `+=`, or calls to `fmt`, `strings` or
  `strconv`. It asks, computes with `TotalsOf` and hands over to `FormatReport`.
- `go vet` and `gofmt` are happy.

The visible tests in `report_test.go` describe the target design, so they do not compile
until `SaleSourceFunc`, `TotalsOf` and `NewDailyReport` exist. Start there. Run them with
`go test ./...`.

> Tip: move in small steps. Extract `TotalsOf` first (pure arithmetic), then
> `FormatReport`, then introduce `SaleSource` and the `Clock` and pass them in.
