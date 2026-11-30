import { dayOf, systemClock } from "./clock.ts";
import { SaleArchive } from "./saleArchive.ts";

/**
 * Prints today's sales per product. It works, but it decides where the sales come from,
 * what day it is, how to add them up and how to print them, all in one method, so nothing
 * here can be tested without the real database and the real clock.
 */
export class DailyReport {
  render(): string {
    const today = dayOf(systemClock);
    const totals = new Map<string, number>();
    let grand = 0;
    for (const sale of new SaleArchive().all()) {
      if (sale.day === today) {
        totals.set(sale.product, (totals.get(sale.product) ?? 0) + sale.cents);
        grand += sale.cents;
      }
    }
    if (totals.size === 0) {
      return `No sales on ${today}`;
    }
    let out = `Sales on ${today}\n`;
    for (const product of [...totals.keys()].sort()) {
      const cents = totals.get(product) ?? 0;
      out += `${product}: ${Math.trunc(cents / 100)}.${String(cents % 100).padStart(2, "0")}\n`;
    }
    out += `TOTAL: ${Math.trunc(grand / 100)}.${String(grand % 100).padStart(2, "0")}`;
    return out;
  }
}

if (import.meta.main) {
  console.log(new DailyReport().render());
}
