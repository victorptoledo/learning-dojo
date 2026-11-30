import assert from "node:assert/strict";
import { test } from "node:test";
import { dayOf, fixedClock, systemClock } from "../clock.ts";
import { DailyReport } from "../dailyReport.ts";
import { DailyTotals } from "../dailyTotals.ts";
import type { Sale } from "../sale.ts";
import { SaleArchive } from "../saleArchive.ts";
import type { SaleSource } from "../saleSource.ts";
import { formatReport } from "../textReport.ts";
import { classBody, code, count } from "./support.ts";

const DAY = "2026-03-14";
const clock = fixedClock("2026-03-14T23:30:00Z", "UTC");

const sourceOf = (...sales: Omit<Sale, "day">[]): SaleSource => ({
  salesOn: (day) => sales.map((sale) => ({ ...sale, day })),
});

test("the report asks the source for the day of the clock", () => {
  const asked: string[] = [];
  const source: SaleSource = {
    salesOn: (day) => {
      asked.push(day);
      return [{ product: "bagel", day, cents: 199 }];
    },
  };
  const text = new DailyReport(source, clock).render();
  assert.deepEqual(asked, [DAY]);
  assert.equal(text, "Sales on 2026-03-14\nbagel: 1.99\nTOTAL: 1.99");
});

test("the clock zone decides the day", () => {
  const tokyo = fixedClock("2026-03-14T23:30:00Z", "Asia/Tokyo");
  assert.equal(new DailyReport(sourceOf(), tokyo).render(), "No sales on 2026-03-15");
});

test("amounts keep two decimals", () => {
  const source = sourceOf(
    { product: "a", cents: 5 },
    { product: "b", cents: 1000 },
    { product: "c", cents: 12345 },
  );
  assert.equal(
    new DailyReport(source, clock).render(),
    "Sales on 2026-03-14\na: 0.05\nb: 10.00\nc: 123.45\nTOTAL: 133.50",
  );
});

test("totals ignore other days and cannot be changed", () => {
  const totals = DailyTotals.of(DAY, [
    { product: "tea", day: DAY, cents: 300 },
    { product: "tea", day: "2026-03-13", cents: 999 },
    { product: "jam", day: DAY, cents: 450 },
  ]);
  assert.equal(totals.grandTotal(), 750);
  assert.deepEqual(Object.keys(totals.byProduct), ["jam", "tea"]);
  assert.equal(totals.day, DAY);
  assert.throws(() => {
    (totals.byProduct as Record<string, number>)["x"] = 1;
  }, TypeError, "byProduct should be frozen (Object.freeze)");
});

test("structure: the archive is one sale source among others", () => {
  assert.match(
    code("saleArchive.ts"),
    /class\s+SaleArchive\s+implements\s+SaleSource\b/,
    "SaleArchive must implement SaleSource",
  );
  assert.match(code("saleSource.ts"), /interface\s+SaleSource\b/, "SaleSource must be an interface");
  const today = dayOf(systemClock);
  const sales = new SaleArchive().salesOn(today);
  assert.equal(sales.length, 3);
  assert.ok(sales.every((sale) => sale.day === today));
});

test("structure: the report depends only on a sale source and a clock", () => {
  const source = sourceOf();
  const report = new DailyReport(source, clock);
  for (const value of Object.values(report)) {
    assert.ok(
      value === source || value === clock,
      "DailyReport should hold the SaleSource and the Clock it is given, nothing else",
    );
  }
  const body = classBody(code("dailyReport.ts"), "DailyReport");
  assert.doesNotMatch(body, /new\s+Date\b|Date\.now\b/, "DailyReport must read the day from its Clock: dayOf(this.clock)");
  assert.equal(count(body, /\bsystemClock\b/), 1, "only the production wiring (withDefaults) may use systemClock");
  assert.equal(count(body, /new\s+SaleArchive\b/), 1, "only the production wiring (withDefaults) may create a SaleArchive");
});

test("structure: the report neither adds up nor formats", () => {
  const body = classBody(code("dailyReport.ts"), "DailyReport");
  for (const forbidden of [/\bfor\s*\(/, /\bwhile\s*\(/, /\.forEach\(/, /\.reduce\(/, /\.map\(/, /\.join\(/, /\+=/, /`/, /padStart/, /toFixed/]) {
    assert.doesNotMatch(
      body,
      forbidden,
      `DailyReport should delegate the arithmetic to DailyTotals and the layout to formatReport; found ${forbidden.source}`,
    );
  }
  assert.equal(
    formatReport(DailyTotals.of(DAY, [{ product: "x", day: DAY, cents: 1 }])),
    "Sales on 2026-03-14\nx: 0.01\nTOTAL: 0.01",
  );
  assert.ok(DailyReport.withDefaults().render().includes("coffee: 7.00"));
});
