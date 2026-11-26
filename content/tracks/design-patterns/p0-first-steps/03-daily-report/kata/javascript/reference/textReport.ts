import type { DailyTotals } from "./dailyTotals.ts";

/** How the totals look on paper. Changing the layout only touches this module. */
export function formatReport(totals: DailyTotals): string {
  const products = Object.entries(totals.byProduct);
  if (products.length === 0) {
    return `No sales on ${totals.day}`;
  }
  return [
    `Sales on ${totals.day}`,
    ...products.map(([product, cents]) => `${product}: ${money(cents)}`),
    `TOTAL: ${money(totals.grandTotal())}`,
  ].join("\n");
}

function money(cents: number): string {
  return `${Math.trunc(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
}
