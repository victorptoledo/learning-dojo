import { PriceEngine } from "../legacy/priceEngine.ts";

/**
 * Prices the catalogue at guest prices for the monthly report. It still calls the legacy engine:
 * migrating it is next quarter's work, so it stays in the fitness baseline. Do not change it.
 */
export class SalesReport {
  readonly #engine = new PriceEngine();

  guestPriceCents(categoryCode: string, unitPriceCents: number, quantity: number): number {
    return this.#engine.calc(categoryCode, unitPriceCents, quantity, "G");
  }
}
