import { type Clock, dayOf, systemClock } from "./clock.ts";
import { DailyTotals } from "./dailyTotals.ts";
import { SaleArchive } from "./saleArchive.ts";
import type { SaleSource } from "./saleSource.ts";
import { formatReport } from "./textReport.ts";

/** Wires the pieces: asks the source for today's sales, totals them and formats them. */
export class DailyReport {
  private readonly source: SaleSource;
  private readonly clock: Clock;

  constructor(source: SaleSource, clock: Clock) {
    this.source = source;
    this.clock = clock;
  }

  /** The production wiring: the real archive and the system clock. */
  static withDefaults(): DailyReport {
    return new DailyReport(new SaleArchive(), systemClock);
  }

  render(): string {
    const today = dayOf(this.clock);
    return formatReport(DailyTotals.of(today, this.source.salesOn(today)));
  }
}

if (import.meta.main) {
  console.log(DailyReport.withDefaults().render());
}
