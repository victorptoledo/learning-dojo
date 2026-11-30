// These tests describe the design you are refactoring towards, so they do not type-check
// until SaleSource, DailyTotals and the new DailyReport constructor exist (see README.md).
import assert from "node:assert/strict";
import { test } from "node:test";
import { fixedClock } from "../clock.ts";
import { DailyReport } from "../dailyReport.ts";
import { DailyTotals } from "../dailyTotals.ts";
import type { SaleSource } from "../saleSource.ts";

const DAY = "2026-03-14";
const clock = fixedClock("2026-03-14T10:00:00Z", "UTC");

test("totals are printed per product in name order", () => {
  const source: SaleSource = {
    salesOn: (day) => [
      { product: "tea", day, cents: 300 },
      { product: "coffee", day, cents: 350 },
      { product: "coffee", day, cents: 355 },
    ],
  };
  const report = new DailyReport(source, clock);

  assert.equal(report.render(), "Sales on 2026-03-14\ncoffee: 7.05\ntea: 3.00\nTOTAL: 10.05");
});

test("a day without sales says so", () => {
  const report = new DailyReport({ salesOn: () => [] }, clock);
  assert.equal(report.render(), "No sales on 2026-03-14");
});

test("the totals can be computed without any report", () => {
  const totals = DailyTotals.of(DAY, [
    { product: "tea", day: DAY, cents: 300 },
    { product: "tea", day: DAY, cents: 250 },
  ]);
  assert.equal(totals.grandTotal(), 550);
  assert.equal(totals.byProduct["tea"], 550);
});
