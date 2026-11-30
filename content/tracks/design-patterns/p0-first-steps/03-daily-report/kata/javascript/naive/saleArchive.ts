import { addDays, dayOf, systemClock } from "./clock.ts";
import type { Sale } from "./sale.ts";
import type { SaleSource } from "./saleSource.ts";

/**
 * Stands in for the shop's sales database. In real life this would run a query; here it
 * returns a fixed list. Leave the data as it is.
 */
export class SaleArchive implements SaleSource {
  all(): Sale[] {
    const today = dayOf(systemClock);
    return [
      { product: "coffee", day: today, cents: 350 },
      { product: "croissant", day: today, cents: 280 },
      { product: "coffee", day: today, cents: 350 },
      { product: "tea", day: addDays(today, -1), cents: 300 },
    ];
  }

  salesOn(day: string): Sale[] {
    return this.all().filter((sale) => sale.day === day);
  }
}
