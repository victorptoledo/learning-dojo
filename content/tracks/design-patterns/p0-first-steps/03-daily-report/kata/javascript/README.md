# Split the Daily Report (TypeScript)

`DailyReport.render()` prints today's sales per product. It works, but one method decides
**where the sales come from** (`new SaleArchive()`), **what day it is**
(`dayOf(systemClock)`), **how to add them up** and **how to print them**. You cannot test it
without the real database and the real clock, and a change to the layout means editing the
same method as a change to the arithmetic.

Refactor it so each reason to change lives in one place and the report depends on
abstractions it is given (the single responsibility and dependency inversion principles).
The output must stay exactly the same. `clock.ts` is the kata's small date library (the role
`java.time` plays in Java): use it, do not change it.

## The target design

| Module | What it exports |
| --- | --- |
| `saleSource.ts` | `interface SaleSource { salesOn(day: string): readonly Sale[] }`: where sales come from. A test passes an object literal. |
| `saleArchive.ts` | `class SaleArchive implements SaleSource` keeps `all()` and its data; `salesOn(day)` returns only the sales of that day |
| `dailyTotals.ts` | `class DailyTotals` with `day` and `byProduct` (cents per product, in name order, frozen with `Object.freeze`); `static of(day, sales)` keeps the sales of `day` and totals them per product; `grandTotal()` |
| `textReport.ts` | `formatReport(totals: DailyTotals): string`: the text layout, unchanged |
| `dailyReport.ts` | `new DailyReport(source: SaleSource, clock: Clock)` and `render()`; `static withDefaults()` wires the real `SaleArchive` and `systemClock` |

Days are `YYYY-MM-DD` strings; `dayOf(clock)` gives the day the clock shows in its time zone.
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

- The behaviour above, with a fake `SaleSource` and a `fixedClock`. The day comes from the
  clock, in the clock's time zone.
- `DailyReport` holds only the `SaleSource` and the `Clock` it is given, never calls
  `new Date()` or `Date.now()`, and uses `systemClock` and `new SaleArchive()` only in
  `withDefaults()`.
- `DailyReport` neither adds up nor formats: no loops, `forEach`, `map`, `reduce`, `join`,
  `+=`, template literals or `padStart` in the class. It asks, computes with `DailyTotals`
  and hands over to `formatReport`.
- `tsc` finds no type errors (strict mode).

The visible tests in `tests/visible.test.ts` describe the target design, so they do not
type-check until `saleSource.ts`, `dailyTotals.ts` and the new constructor exist. Start
there. Run them with `npm test`.

> Tip: move in small steps. Extract `DailyTotals.of` first (pure arithmetic), then
> `formatReport`, then introduce `SaleSource` and the clock and pass them in.
