import { type Clock, dayOf, systemClock } from "./clock.ts";
import { SaleArchive } from "./saleArchive.ts";
import type { SaleSource } from "./saleSource.ts";

/**
 * Naive: the source and the clock are injected, so it is testable, but render() still adds
 * up and formats by itself. The structure tests must catch it.
 */
export class DailyReport {
  private readonly source: SaleSource;
  private readonly clock: Clock;

  constructor(source: SaleSource, clock: Clock) {
    this.source = source;
    this.clock = clock;
  }

  static withDefaults(): DailyReport {
    return new DailyReport(new SaleArchive(), systemClock);
  }

  render(): string {
    const today = dayOf(this.clock);
    const totals = new Map<string, number>();
    let grand = 0;
    for (const sale of this.source.salesOn(today)) {
      totals.set(sale.product, (totals.get(sale.product) ?? 0) + sale.cents);
      grand += sale.cents;
    }
    if (totals.size === 0) {
      return `No sales on ${today}`;
    }
    const money = (cents: number) => `${Math.trunc(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
    const lines = [`Sales on ${today}`];
    for (const product of [...totals.keys()].sort()) {
      lines.push(`${product}: ${money(totals.get(product) ?? 0)}`);
    }
    lines.push(`TOTAL: ${money(grand)}`);
    return lines.join("\n");
  }
}
