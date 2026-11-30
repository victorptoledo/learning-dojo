import type { Sale } from "./sale.ts";

/** The arithmetic of the report, with no I/O: easy to test on its own. */
export class DailyTotals {
  readonly day: string;
  /** Cents per product, in name order; frozen, so nobody changes it behind the report. */
  readonly byProduct: Readonly<Record<string, number>>;

  private constructor(day: string, byProduct: Record<string, number>) {
    this.day = day;
    const ordered = Object.entries(byProduct).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    this.byProduct = Object.freeze(Object.fromEntries(ordered));
  }

  /** Totals per product of the sales made on `day`; sales of other days are ignored. */
  static of(day: string, sales: readonly Sale[]): DailyTotals {
    const totals: Record<string, number> = {};
    for (const sale of sales) {
      if (sale.day === day) {
        totals[sale.product] = (totals[sale.product] ?? 0) + sale.cents;
      }
    }
    return new DailyTotals(day, totals);
  }

  grandTotal(): number {
    return Object.values(this.byProduct).reduce((sum, cents) => sum + cents, 0);
  }
}
